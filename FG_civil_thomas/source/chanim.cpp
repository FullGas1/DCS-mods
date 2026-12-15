// chanim - plays draw-argument animations on DCS ground units (prototype).
//
// A Lua 5.1 module to load in the DCS "gui" state (net.dostring_in('gui', ...)):
//   chanim.set(unitId, argument, value)            -> boolean
//   chanim.play(unitId, argument, periodSec, loop) -> number of active tracks
//   chanim.stop(unitId [, argument])               -> number of active tracks
//   chanim.update(modelTime)                       -> number of active tracks
//   chanim.version()                               -> string
// unitId is the runtime id of the unit (unit:getObjectID() or unit.id_).
//
// The engine side is one virtual method of ground vehicles and infantry, woCar::setDrawArgumentValue
// (exported by Transport.dll, bounds checked by the engine). An object is only written to when its
// virtual table really holds that method. No pointer is kept between two calls.

#include <windows.h>
#include <cmath>
#include <vector>

struct lua_State;
typedef int (*lua_CFunction)(lua_State*);
struct luaL_Reg { const char* name; lua_CFunction func; };

#define LUA_API_FN(ret, name, args) typedef ret (*name##_t) args; static name##_t p_##name = nullptr;
LUA_API_FN(void, lua_pushstring, (lua_State*, const char*))
LUA_API_FN(void, lua_pushboolean, (lua_State*, int))
LUA_API_FN(void, lua_pushnumber, (lua_State*, double))
LUA_API_FN(int, lua_toboolean, (lua_State*, int))
LUA_API_FN(int, lua_gettop, (lua_State*))
LUA_API_FN(double, luaL_checknumber, (lua_State*, int))
LUA_API_FN(void, luaL_register, (lua_State*, const char*, const luaL_Reg*))

static bool loadLuaApi() {
    HMODULE lua = GetModuleHandleA("lua.dll");
    if (!lua) return false;
#define GET(name) p_##name = (name##_t)GetProcAddress(lua, #name); if (!p_##name) return false;
    GET(lua_pushstring) GET(lua_pushboolean) GET(lua_pushnumber) GET(lua_toboolean)
    GET(lua_gettop) GET(luaL_checknumber) GET(luaL_register)
#undef GET
    return true;
}

typedef void* (*Lookup)(void* manager, unsigned int id);
typedef void* (*EntryObject)(void* entry);
typedef void (*SetArgument)(void* object, int argument, float value);

// Offsets, in bytes, inside the virtual tables.
static const int kLookupSlot = 0x10;       // RegisterManager: entry by id
static const int kGetObjectSlot = 0x38;    // register entry: the moving object
static const int kSetArgumentSlot = 0x188; // moving object: setDrawArgumentValue

static void** gManager = nullptr;     // RegisterManager::instance
static void* gSetArgument = nullptr;  // woCar::setDrawArgumentValue

static bool resolveEngine() {
    if (gManager && gSetArgument) return true;
    HMODULE objects = GetModuleHandleA("edObjects.dll");
    HMODULE transport = GetModuleHandleA("Transport.dll");
    if (!objects || !transport) return false;
    gManager = (void**)GetProcAddress(objects, "?instance@RegisterManager@@2PEAV1@EA");
    gSetArgument = (void*)GetProcAddress(transport, "?setDrawArgumentValue@woCar@@UEAAXHM@Z");
    return gManager && gSetArgument;
}

static void* slot(void* object, int offset) {
    return (*(void***)object)[offset / sizeof(void*)];
}

// Returns false when the id is not (or no longer) a ground unit.
static bool writeArgument(unsigned int id, int argument, float value) {
    if (!resolveEngine()) return false;
    __try {
        void* manager = *gManager;
        if (!manager) return false;
        void* entry = ((Lookup)slot(manager, kLookupSlot))(manager, id);
        if (!entry) return false;
        void* object = ((EntryObject)slot(entry, kGetObjectSlot))(entry);
        if (!object || slot(object, kSetArgumentSlot) != gSetArgument) return false;
        ((SetArgument)gSetArgument)(object, argument, value);
        return true;
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        return false;
    }
}

struct Track {
    unsigned int id;
    int argument;
    double period;
    double start;  // model time of the first update, negative before it
    bool loop;
};

static std::vector<Track> gTracks;

static void removeTracks(unsigned int id, int argument) {
    for (size_t i = gTracks.size(); i-- > 0;) {
        if (gTracks[i].id == id && (argument < 0 || gTracks[i].argument == argument)) {
            gTracks.erase(gTracks.begin() + i);
        }
    }
}

static int pushCount(lua_State* L) {
    p_lua_pushnumber(L, (double)gTracks.size());
    return 1;
}

static int l_set(lua_State* L) {
    unsigned int id = (unsigned int)p_luaL_checknumber(L, 1);
    int argument = (int)p_luaL_checknumber(L, 2);
    float value = (float)p_luaL_checknumber(L, 3);
    p_lua_pushboolean(L, writeArgument(id, argument, value));
    return 1;
}

static int l_play(lua_State* L) {
    Track track;
    track.id = (unsigned int)p_luaL_checknumber(L, 1);
    track.argument = (int)p_luaL_checknumber(L, 2);
    track.period = p_luaL_checknumber(L, 3);
    track.loop = p_lua_toboolean(L, 4) != 0;
    track.start = -1.0;
    if (track.argument >= 0 && track.period > 0.0) {
        removeTracks(track.id, track.argument);
        gTracks.push_back(track);
    }
    return pushCount(L);
}

static int l_stop(lua_State* L) {
    unsigned int id = (unsigned int)p_luaL_checknumber(L, 1);
    int argument = p_lua_gettop(L) >= 2 ? (int)p_luaL_checknumber(L, 2) : -1;
    removeTracks(id, argument);
    return pushCount(L);
}

static int l_update(lua_State* L) {
    double now = p_luaL_checknumber(L, 1);
    for (size_t i = gTracks.size(); i-- > 0;) {
        Track& track = gTracks[i];
        if (track.start < 0.0 || now < track.start) track.start = now;
        double phase = (now - track.start) / track.period;
        bool finished = !track.loop && phase >= 1.0;
        double value = finished ? 1.0 : std::fmod(phase, 1.0);
        if (!writeArgument(track.id, track.argument, (float)value) || finished) {
            gTracks.erase(gTracks.begin() + i);
        }
    }
    return pushCount(L);
}

static int l_version(lua_State* L) {
    p_lua_pushstring(L, resolveEngine() ? "chanim 0.1" : "chanim 0.1 (engine symbols not found)");
    return 1;
}

static const luaL_Reg kFunctions[] = {
    { "set", l_set }, { "play", l_play }, { "stop", l_stop },
    { "update", l_update }, { "version", l_version }, { nullptr, nullptr }
};

extern "C" __declspec(dllexport) int luaopen_chanim(lua_State* L) {
    if (!loadLuaApi()) return 0;
    p_luaL_register(L, "chanim", kFunctions);
    return 1;
}
