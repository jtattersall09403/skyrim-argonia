// ArgoniaCatchUp: a saved game keeps every property of a running script as it was when the script first ran, so an
// update of our plugins never reaches it (measured on the owner's saves, docs/design/save-carry.md). After each load
// this sets each property of our own scripts that differs from what our plugins hold now, read from
// Data/SKSE/Plugins/ArgoniaCatchUp.txt (tools/savecarry/catchup.py writes it from the very plugins beside it), and puts
// back in their own place the people a fault of ours sent elsewhere, on the condition the file gives. None of our
// scripts changes a property of its own in play (tools/tests/test_savecarry_catchup.py holds that), so what differs is
// old. A value of another type than the property is declared with is left and logged. The save's file is never touched.
#include "pch.h"

#include <filesystem>
#include <fstream>
#include <iterator>

#include "catchup.h"

#undef GetObject   // the Windows headers' macro over Variable::GetObject

using namespace argonia::catchup;
using namespace RE::BSScript;
using Raw = TypeInfo::RawType;

namespace {

Data g_data;

RE::TESForm* Form(const FormKey& k) {
  return RE::TESDataHandler::GetSingleton()->LookupForm(k.id, k.plugin);
}

// the script engine's handle of a form, or of a quest's alias; the type id is the thing's own. A line of talk is not
// in memory until its topic is opened, though the save's script on it is: its handle is then made from its id alone,
// with no thing
struct Bound { const void* thing = nullptr; RE::VMTypeID type = 0; RE::VMHandle handle = 0; };
std::optional<Bound> Bind(RE::BSScript::IVirtualMachine* vm, const FormKey& k) {
  auto* form = Form(k);
  if (!form) {
    const auto id = RE::TESDataHandler::GetSingleton()->LookupFormID(k.id, k.plugin);
    if (!id || k.alias >= 0) return std::nullopt;
    const auto* any = RE::PlayerCharacter::GetSingleton();   // a form's handle is its id under one mark that all forms share
    const auto h = vm->GetObjectHandlePolicy()->GetHandleForObject(static_cast<RE::VMTypeID>(any->GetFormType()), any);
    return Bound{nullptr, 0, form_handle(h, id)};
  }
  Bound b{form, static_cast<RE::VMTypeID>(form->GetFormType())};
  if (k.alias >= 0) {
    auto* quest = form->As<RE::TESQuest>();
    if (!quest) return std::nullopt;
    b.thing = nullptr;
    RE::BSReadLockGuard lock(quest->aliasAccessLock);
    for (auto* a : quest->aliases)
      if (a && a->aliasID == static_cast<std::uint32_t>(k.alias)) b = {a, a->GetVMTypeID()};
    if (!b.thing) return std::nullopt;
  }
  b.handle = vm->GetObjectHandlePolicy()->GetHandleForObject(b.type, b.thing);
  return b;
}

One Now(const Variable& v) {
  if (v.IsBool()) return v.GetBool();
  if (v.IsInt()) return v.GetSInt();
  if (v.IsFloat()) return v.GetFloat();
  if (v.IsString()) return std::string(v.GetString());
  if (v.IsObject())
    if (auto o = v.GetObject()) return Handle{o->GetHandle()};
  return {};
}

// the scalar type a file's letter needs of the property's declared type
bool Fits(char t, const TypeInfo& d) {
  switch (t) {
    case 'b': return d.IsBool();
    case 'i': return d.IsInt();
    case 'f': return d.IsFloat();
    case 's': return d.IsString();
    case 'o': return d.IsObject();
    default: return false;
  }
}
bool FitsArray(char t, const TypeInfo& d) {
  switch (t) {
    case 'b': return d.GetRawType() == Raw::kBoolArray;
    case 'i': return d.GetRawType() == Raw::kIntArray;
    case 'f': return d.GetRawType() == Raw::kFloatArray;
    case 's': return d.GetRawType() == Raw::kStringArray;
    case 'o': return d.IsObjectArray();
    default: return false;
  }
}

struct Wanted { One value; std::optional<Bound> thing; };

// one value of the file against the running game; nullopt when it is a form this game has not
std::optional<Wanted> Want(RE::BSScript::IVirtualMachine* vm, char t, const std::string& s) {
  if (t != 'o') return Wanted{scalar(t, s), {}};
  const auto k = form_key(s);
  if (!k) return Wanted{};
  auto b = Bind(vm, *k);
  if (!b || !b->thing) return std::nullopt;
  return Wanted{Handle{b->handle}, b};
}

// sets a variable of a declared scalar type; false when a form of a script type of ours has no such script
bool Set(Variable& v, const Wanted& w, const TypeInfo& type, RE::BSScript::IVirtualMachine* vm) {
  if (const auto* b = std::get_if<bool>(&w.value)) v.SetBool(*b);
  else if (const auto* i = std::get_if<std::int32_t>(&w.value)) v.SetSInt(*i);
  else if (const auto* f = std::get_if<float>(&w.value)) v.SetFloat(*f);
  else if (const auto* s = std::get_if<std::string>(&w.value)) v.SetString(*s);
  else if (!w.thing) v = Variable(type);
  else {
    auto* cls = type.GetTypeInfo();
    RE::BSTSmartPointer<Object> obj;
    if (cls && !vm->FindBoundObject(w.thing->handle, cls->GetName(), obj)) {
      Variable own;                    // a form of a native type: an object of the form's own type stands for it
      RE::BSScript::PackHandle(&own, w.thing->thing, w.thing->type);
      if (own.IsObject()) obj = own.GetObject();
    }
    for (auto* c = obj ? obj->GetTypeInfo() : nullptr;; c = c->GetParent()) {
      if (!c) return false;            // not of the declared type
      if (c == cls) break;
    }
    v.SetObject(obj, type.GetRawType());
  }
  return true;
}

const TypeInfo* Declared(Object& o, const RE::BSFixedString& name) {
  for (auto* c = o.GetTypeInfo(); c; c = c->GetParent()) {
    const auto* p = c->GetPropertyIter();
    for (std::uint32_t i = 0; i < c->GetNumProperties(); ++i)
      if (p[i].name == name) return &p[i].info.type;
  }
  return nullptr;
}

enum class Result { same, set, absent, failed };

Result Catch(RE::BSScript::IVirtualMachine* vm, const Row& r) {
  const auto b = Bind(vm, r.form);
  RE::BSTSmartPointer<Object> obj;
  if (!b || !vm->FindBoundObject(b->handle, r.script.c_str(), obj) || !obj) return Result::absent;
  const RE::BSFixedString name(r.property);
  auto* var = obj->GetProperty(name);
  const auto* type = Declared(*obj, name);
  if (!var || !type || !(r.array ? FitsArray(r.type, *type) : Fits(r.type, *type))) return Result::failed;
  std::vector<Wanted> want;
  std::vector<One> wanted, now;
  for (const auto& s : r.values) {
    auto w = Want(vm, r.type, s);
    if (!w) return Result::failed;
    wanted.push_back(w->value);
    want.push_back(std::move(*w));
  }
  if (r.array) {
    if (auto a = var->IsArray() ? var->GetArray() : nullptr)
      for (const auto& v : *a) now.push_back(Now(v));
  } else now.push_back(Now(*var));
  if (same(now, wanted)) return Result::same;
  if (!r.array) return Set(*var, want[0], *type, vm) ? Result::set : Result::failed;
  RE::BSTSmartPointer<Array> arr;
  // an array of forms is typed by its class, one of plain values by the plain type ten below it
  const TypeInfo element(type->IsObjectArray() ? type->GetTypeInfo()->GetRawType()
                                               : static_cast<Raw>(static_cast<std::uint32_t>(type->GetRawType()) - 10));
  if (!want.empty()) {
    if (!vm->CreateArray(element, static_cast<std::uint32_t>(want.size()), arr) || !arr) return Result::failed;
    for (std::uint32_t i = 0; i < want.size(); ++i)
      if (!Set((*arr)[i], want[i], element, vm)) return Result::failed;
    var->SetArray(arr);
  } else *var = Variable(*type);
  return Result::set;
}

// puts a reference where its plugin places it: the room, or the world and its point there. CommonLib's own
// MoveToEditorLocation is not used: it takes the place's point into the world its map marker stands in, so a person of a
// room is dropped into the open world (measured: Keel-Raa, #131). Returns the room or world, null when it has none.
const RE::TESForm* SendHome(RE::TESObjectREFR* ref) {
  RE::NiPoint3 pos, rot;
  RE::TESForm* where = nullptr;
  if (!ref->GetEditorLocation2(pos, rot, where, nullptr) || !where) return nullptr;
  auto* room = where->As<RE::TESObjectCELL>();
  auto* world = where->As<RE::TESWorldSpace>();
  if (!room && !world) return nullptr;
  // the engine's own move of a reference (TESObjectREFR::MoveTo_Impl, private in CommonLib)
  using Move = void(RE::TESObjectREFR*, const RE::ObjectRefHandle&, RE::TESObjectCELL*, RE::TESWorldSpace*,
                    const RE::NiPoint3&, const RE::NiPoint3&);
  static REL::Relocation<Move> move{RELOCATION_ID(56227, 56626)};
  move(ref, RE::ObjectRefHandle(), room, world, pos, rot);
  return where;
}

void CatchUp() {
  auto* vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
  if (!vm) return;
  int n[4] = {};
  for (const auto& r : g_data.rows) {
    const auto got = Catch(vm, r);
    ++n[static_cast<int>(got)];
    if (got == Result::set || got == Result::failed)
      SKSE::log::info("{} {}|{:06X}|{} {} {} ({} values)", got == Result::set ? "set   " : "FAILED", r.form.plugin,
                      r.form.id, r.form.alias, r.script, r.property, r.values.size());
  }
  for (const auto& m : g_data.moves) {
    auto* f = Form(m.ref);
    auto* ref = f ? f->As<RE::TESObjectREFR>() : nullptr;
    auto* q = Form(m.quest);
    auto* quest = q ? q->As<RE::TESQuest>() : nullptr;
    auto* cell = Form(m.cell);
    if (!ref || !quest || !cell) {
      SKSE::log::info("FAILED move {}|{:06X}: no {}", m.ref.plugin, m.ref.id,
                      !ref ? "such person" : !quest ? "such quest" : "such cell");
      continue;
    }
    auto* in = ref->GetParentCell();
    if (!in) in = ref->GetSaveParentCell();
    if (goes_home(m, in == cell, quest->GetCurrentStageID())) {
      const auto* to = SendHome(ref);
      SKSE::log::info("{} {}|{:06X} to its own place, {:08X}", to ? "moved " : "FAILED", m.ref.plugin, m.ref.id,
                      to ? to->GetFormID() : 0);
    }
  }
  SKSE::log::info("after the load: {} values as the plugins have them, {} set, {} on scripts not running, {} failed",
                  n[0], n[1], n[2], n[3]);
}

void OnMessage(SKSE::MessagingInterface::Message* m) {
  // the message's data is true when the save loaded
  if (m->type == SKSE::MessagingInterface::kPostLoadGame && m->data) SKSE::GetTaskInterface()->AddTask(CatchUp);
}

}  // namespace

SKSEPluginLoad(const SKSE::LoadInterface* skse) {
  SKSE::Init(skse);
  std::ifstream f("Data/SKSE/Plugins/ArgoniaCatchUp.txt", std::ios::binary);
  g_data = parse(std::string(std::istreambuf_iterator<char>(f), {}));
  for (const auto& b : g_data.bad) SKSE::log::info("FAILED to read: {}", b);
  SKSE::log::info("{} values and {} moves read", g_data.rows.size(), g_data.moves.size());
  return g_data.rows.empty() || SKSE::GetMessagingInterface()->RegisterListener(OnMessage);
}
