// ArgoniaSignNames: a sign or banner of ours shows its name under the crosshair with no key, as the engine shows a
// name alone with its text-only crosshair message (HUD_MESSAGE_TYPE kSetCrosshairTargetTextOnly). HUDMenu's
// ProcessMessage (vtable slot 0x04) is wrapped: a crosshair message whose target is one of our sign bases (core/
// signnames.h) is sent on as text-only with the base's name. Mode=flag in ArgoniaSignNames.ini instead sets the
// reference's block-activate and hide-activate-text flags, as Papyrus BlockActivation(true, true) does (the probe
// that tells which way the engine shows a name alone). Address Library ids only (decision 0003).
#include "pch.h"

#include "signnames.h"

using namespace argonia::signnames;

namespace {

Mode g_mode = Mode::hud;

bool IsSign(RE::TESObjectREFR* ref) {
  auto* base = ref ? ref->GetBaseObject() : nullptr;
  auto* acti = base ? base->As<RE::TESObjectACTI>() : nullptr;
  if (!acti) return false;
  auto* file = acti->GetFile(0);
  return file && is_sign(file->GetFilename(), acti->GetModel());
}

struct ProcessMessage {
  static RE::UI_MESSAGE_RESULTS thunk(RE::HUDMenu* self, RE::UIMessage& msg) {
    if (g_mode != Mode::off && msg.type == RE::UI_MESSAGE_TYPE::kUpdate && msg.data) {
      auto* hud = static_cast<RE::HUDData*>(msg.data);
      if (hud->type == RE::HUD_MESSAGE_TYPE::kSetCrosshairTarget) {
        auto ref = hud->crosshairRef.get();
        if (ref && IsSign(ref.get())) {
          if (g_mode == Mode::hud) {
            hud->type = RE::HUD_MESSAGE_TYPE::kSetCrosshairTargetTextOnly;
            hud->text = ref->GetBaseObject()->GetName();
          } else {
            ref->extraList.SetExtraFlags(RE::ExtraFlags::Flag::kBlockActivate, true);
            ref->extraList.SetExtraFlags(RE::ExtraFlags::Flag::kBlockActivateText, true);
          }
        }
      }
    }
    return func(self, msg);
  }
  static inline REL::Relocation<decltype(thunk)> func;
};

}  // namespace

SKSEPluginLoad(const SKSE::LoadInterface* skse) {
  SKSE::Init(skse);
  char buf[16]{};
  GetPrivateProfileStringA("General", "Mode", "hud", buf, sizeof(buf), "Data/SKSE/Plugins/ArgoniaSignNames.ini");
  g_mode = mode_of(buf);
  REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_HUDMenu[0] };
  ProcessMessage::func = vtbl.write_vfunc(0x04, ProcessMessage::thunk);
  return true;
}
