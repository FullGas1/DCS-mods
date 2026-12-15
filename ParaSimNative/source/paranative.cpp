// paranative: native Lua 5.1 module for DCS World: native paradrop of a GROUND UNIT (woCar)
// under a parachute, without a carrier, through the engine's own mechanism:
//   void woCar::initAirDropCar(unsigned int carrierId, const wPosition3<float>& pos, const osg::Vec3f& vel)
// (Transport.dll, exported; the engine itself calls it with carrierId = 0).
// On landing, the engine turns the paratrooper back into a normal ground unit.
//
// Engine object lookup from the Lua object id (Unit:getObjectID()):
//   RegisterManager::instance (edObjects.dll) -> vfunc[+0x10](id) -> Registered* -> vfunc[+0x38]() -> MovingObject*
// Safety: initAirDropCar is only called when the object's first vtable is ??_7woCar@@6BviObject@@@.
//
// 0.3.2: the two engine functions called by their vtable slot are checked before any call (layout_error()):
//   - RegisterManager slot +0x10 must be the known lookup function: hash of its code, see LOOKUP_HASH;
//   - woCar slot +0x38 must be MovingObject::cast_MovingObject (WorldGeneral.dll, exported name);
// the +0x38 call is made only on an object whose vtable is the woCar one; an exception caught in an engine call
// disables the module until DCS restarts. ready() reports all of it, so the caller can fall back by itself.
//
// Lua :
//   local pn = require('paranative')
//   pn.probe(unitId)                          -> true|false, message (no side effect)
//   pn.airdrop(unitId, x,y,z, vx,vy,vz)       -> true|false, message
//   pn.ready()                                -> true|false, message (engine symbols found and layout as expected?)
// wPosition3<float>: 4 rows of 16 bytes (x axis, y axis, z axis, position at +0x30).

#include <windows.h>
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <cmath>

struct lua_State;
typedef int (*lua_CFunction)(lua_State*);
struct luaL_Reg { const char* name; lua_CFunction func; };
#define LUA_FN(ret, name, args) typedef ret(*name##_t) args; static name##_t p_##name = nullptr;
LUA_FN(void, lua_pushstring, (lua_State*, const char*))
LUA_FN(void, lua_pushboolean, (lua_State*, int))
LUA_FN(double, luaL_checknumber, (lua_State*, int))
LUA_FN(void, luaL_register, (lua_State*, const char*, const luaL_Reg*))

static bool load_lua_api() {
    HMODULE h = GetModuleHandleA("lua.dll");
    if (!h) return false;
#define GET(name) p_##name = (name##_t)GetProcAddress(h, #name); if (!p_##name) return false;
    GET(lua_pushstring) GET(lua_pushboolean) GET(luaL_checknumber) GET(luaL_register)
#undef GET
    return true;
}

#pragma pack(push, 1)
struct Vec3f { float x, y, z; };
struct WPos3f {             // wPosition3<float>
    float ax[4];            // 0x00 x axis
    float ay[4];            // 0x10 y axis
    float az[4];            // 0x20 z axis
    float p[4];             // 0x30 position
};
#pragma pack(pop)
static_assert(sizeof(WPos3f) == 0x40, "WPos3f");

typedef void* (*vfunc_lookup_t)(void* self, unsigned int id);   // RegisterManager vfunc +0x10
typedef void* (*vfunc_getmo_t)(void* self);                     // Registered vfunc +0x38
typedef void  (*initAirDropCar_t)(void* car, unsigned int carrierId, const WPos3f& pos, const Vec3f& vel);

static const size_t SLOT_LOOKUP = 0x10 / 8;  // RegisterManager vtable
static const size_t SLOT_GETMO  = 0x38 / 8;  // woCar vtable (the one at the start of the object)

// The function at RegisterManager slot +0x10 has no exported name. Its code is checked instead: FNV-1a 64 of its first
// LOOKUP_LEN bytes, the 4 bytes of its relative call (at LOOKUP_REL32) counted as zero. The value is the same on the
// 8 DCS builds measured, 2.9.29.27278 to 2.9.33.31054 (edObjects.dll of 2026-08-22 to 2026-12-04). A build that
// changes this function makes ready() false: no drop, the caller falls back, until the value is updated.
static const size_t   LOOKUP_LEN   = 50;
static const size_t   LOOKUP_REL32 = 13;
static const uint64_t LOOKUP_HASH  = 0x1ce0315f3bd6694eULL;

static void** p_regmgr = nullptr;            // address of the static RegisterManager::instance
static void*  p_vt_woCar = nullptr;          // ??_7woCar@@6BviObject@@@
static initAirDropCar_t p_airdrop = nullptr;
static void*  p_mo_cast = nullptr;           // MovingObject::cast_MovingObject (WorldGeneral.dll)

// set once an engine call raised an exception: every call is refused until DCS restarts
static char g_disabled[200] = "";

static void disable(const char* what, DWORD code) {
    if (!g_disabled[0])
        snprintf(g_disabled, sizeof g_disabled, "disabled until DCS restarts: %s raised exception 0x%08lX", what, code);
}

// follows the jumps a vtable slot or an exported name may point to (import thunk, incremental-link jump)
static const unsigned char* follow(const void* f) {
    const unsigned char* p = (const unsigned char*)f;
    for (int i = 0; p && i < 4; i++) {
        if (p[0] == 0xFF && p[1] == 0x25)                                   // jmp [rip+disp32]
            p = *(const unsigned char* const*)(p + 6 + *(const int32_t*)(p + 2));
        else if (p[0] == 0x48 && p[1] == 0xFF && p[2] == 0x25)              // rex.w jmp [rip+disp32]
            p = *(const unsigned char* const*)(p + 7 + *(const int32_t*)(p + 3));
        else if (p[0] == 0xE9)                                              // jmp rel32
            p = p + 5 + *(const int32_t*)(p + 1);
        else break;
    }
    return p;
}

static uint64_t code_hash(const unsigned char* p) {
    uint64_t h = 0xcbf29ce484222325ULL;
    for (size_t i = 0; i < LOOKUP_LEN; i++) {
        unsigned char c = (i >= LOOKUP_REL32 && i < LOOKUP_REL32 + 4) ? 0 : p[i];
        h = (h ^ c) * 0x100000001b3ULL;
    }
    return h;
}

// nullptr when the two functions called by slot are the expected ones; reads memory only, calls nothing
static const char* layout_error_raw() {
    void* rm = *p_regmgr;
    if (!rm) return "RegisterManager::instance not created yet";
    if (code_hash(follow((*(void***)rm)[SLOT_LOOKUP])) != LOOKUP_HASH)
        return "engine layout changed: RegisterManager slot +0x10 is not the known object lookup";
    if (follow(((void**)p_vt_woCar)[SLOT_GETMO]) != follow(p_mo_cast))
        return "engine layout changed: woCar slot +0x38 is not MovingObject::cast_MovingObject";
    return nullptr;
}
static const char* layout_error() {
    __try { return layout_error_raw(); }
    __except (EXCEPTION_EXECUTE_HANDLER) { return "engine layout check: exception while reading"; }
}

// nullptr when the module can call the engine
static const char* resolve() {
    if (g_disabled[0]) return g_disabled;
    HMODULE eo = GetModuleHandleA("edObjects.dll"), tr = GetModuleHandleA("Transport.dll");
    HMODULE wg = GetModuleHandleA("WorldGeneral.dll");
    if (!eo) return "edObjects.dll not loaded";
    if (!tr) return "Transport.dll not loaded";
    if (!wg) return "WorldGeneral.dll not loaded";
    p_regmgr = (void**)GetProcAddress(eo, "?instance@RegisterManager@@2PEAV1@EA");
    p_vt_woCar = (void*)GetProcAddress(tr, "??_7woCar@@6BviObject@@@");
    p_airdrop = (initAirDropCar_t)GetProcAddress(tr, "?initAirDropCar@woCar@@QEAAXIAEBV?$wPosition3@M@@AEBVVec3f@osg@@@Z");
    p_mo_cast = (void*)GetProcAddress(wg, "?cast_MovingObject@MovingObject@@UEAAPEAV1@XZ");
    if (!p_regmgr) return "symbol RegisterManager::instance not found";
    if (!p_vt_woCar) return "woCar vtable not found";
    if (!p_airdrop) return "symbol woCar::initAirDropCar not found";
    if (!p_mo_cast) return "symbol MovingObject::cast_MovingObject not found";
    return layout_error();
}

// guarded lookup: id -> MovingObject*, then read its first vtable. The +0x38 call is made only on a woCar: on any
// other object, its own vtable is returned and the caller refuses it.
static DWORD safe_find(unsigned int id, void** outMo, void** outVt) {
    __try {
        void* rm = *p_regmgr;
        *outMo = nullptr; *outVt = nullptr;
        if (!rm) return 0;
        void** vt = *(void***)rm;
        void* reg = ((vfunc_lookup_t)vt[SLOT_LOOKUP])(rm, id);
        if (!reg) return 0;
        void** vt2 = *(void***)reg;
        if ((void*)vt2 != p_vt_woCar) { *outMo = reg; *outVt = vt2; return 0; }
        void* mo = ((vfunc_getmo_t)vt2[SLOT_GETMO])(reg);
        *outMo = mo;
        if (mo) *outVt = *(void**)mo;
        return 0;
    } __except (EXCEPTION_EXECUTE_HANDLER) { return GetExceptionCode(); }
}
static DWORD safe_airdrop(void* car, const WPos3f* pos, const Vec3f* vel) {
    __try { p_airdrop(car, 0, *pos, *vel); return 0; }
    __except (EXCEPTION_EXECUTE_HANDLER) { return GetExceptionCode(); }
}

static int fail(lua_State* L, const char* msg) { p_lua_pushboolean(L, 0); p_lua_pushstring(L, msg); return 2; }

static int l_probe(lua_State* L) {
    unsigned int id = (unsigned int)p_luaL_checknumber(L, 1);
    if (const char* e = resolve()) return fail(L, e);
    void* mo = nullptr; void* vt = nullptr;
    char msg[256];
    if (DWORD c = safe_find(id, &mo, &vt)) {
        disable("object lookup", c);
        snprintf(msg, sizeof msg, "lookup id=%u: exception 0x%08lX", id, c); return fail(L, msg);
    }
    if (!mo) { snprintf(msg, sizeof msg, "id=%u: object not found", id); return fail(L, msg); }
    bool isCar = (vt == p_vt_woCar);
    snprintf(msg, sizeof msg, "id=%u object @%p vtable @%p (woCar expected @%p) -> %s", id, mo, vt, p_vt_woCar, isCar ? "woCar" : "NOT a woCar");
    p_lua_pushboolean(L, isCar); p_lua_pushstring(L, msg);
    return 2;
}

static int l_airdrop(lua_State* L) {
    unsigned int id = (unsigned int)p_luaL_checknumber(L, 1);
    double x = p_luaL_checknumber(L, 2), y = p_luaL_checknumber(L, 3), z = p_luaL_checknumber(L, 4);
    double vx = p_luaL_checknumber(L, 5), vy = p_luaL_checknumber(L, 6), vz = p_luaL_checknumber(L, 7);
    if (const char* e = resolve()) return fail(L, e);
    void* mo = nullptr; void* vt = nullptr;
    char msg[256];
    if (DWORD c = safe_find(id, &mo, &vt)) {
        disable("object lookup", c);
        snprintf(msg, sizeof msg, "lookup id=%u: exception 0x%08lX", id, c); return fail(L, msg);
    }
    if (!mo) { snprintf(msg, sizeof msg, "id=%u: object not found", id); return fail(L, msg); }
    if (vt != p_vt_woCar) { snprintf(msg, sizeof msg, "id=%u is not a woCar ground unit (vtable @%p)", id, vt); return fail(L, msg); }

    WPos3f pos; memset(&pos, 0, sizeof pos);
    double h = sqrt(vx * vx + vz * vz);
    float fx = (float)(h > 0.01 ? vx / h : 1.0), fz = (float)(h > 0.01 ? vz / h : 0.0);
    pos.ax[0] = fx;  pos.ax[2] = fz;            // x axis = heading of the horizontal speed
    pos.ay[1] = 1.0f;                           // y axis = up
    pos.az[0] = -fz; pos.az[2] = fx;            // z axis = x ^ y
    pos.p[0] = (float)x; pos.p[1] = (float)y; pos.p[2] = (float)z;
    Vec3f vel = { (float)vx, (float)vy, (float)vz };

    if (DWORD c = safe_airdrop(mo, &pos, &vel)) {
        disable("initAirDropCar", c);
        snprintf(msg, sizeof msg, "initAirDropCar: exception 0x%08lX", c); return fail(L, msg);
    }
    snprintf(msg, sizeof msg, "initAirDropCar OK id=%u", id);
    p_lua_pushboolean(L, 1); p_lua_pushstring(L, msg);
    return 2;
}

// can the module drop? engine symbols found, layout as expected, not disabled (no unit needed, no side effect)
static int l_ready(lua_State* L) {
    if (const char* e = resolve()) return fail(L, e);
    p_lua_pushboolean(L, 1); p_lua_pushstring(L, "engine symbols found, layout checked");
    return 2;
}

static int l_version(lua_State* L) { p_lua_pushstring(L, "paranative 0.3.2 (woCar::initAirDropCar, layout checked)"); return 1; }

static const luaL_Reg funcs[] = { { "probe", l_probe }, { "airdrop", l_airdrop }, { "ready", l_ready }, { "version", l_version }, { nullptr, nullptr } };

extern "C" __declspec(dllexport) int luaopen_paranative(lua_State* L) {
    if (!load_lua_api()) return 0;
    p_luaL_register(L, "paranative", funcs);
    return 1;
}
