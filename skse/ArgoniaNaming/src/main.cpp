// ArgoniaNaming: the opening's two halves of Skyrim's race menu (RaceSex Menu), split apart.
//   ArgoniaNaming.Shape()    a new game's race, face and body screen: Done closes it, with no "name your character"
//                            prompt and no name entry
//   ArgoniaNaming.NameOnly() Okeeh's question: the menu opens on its name entry alone (the race, face and body panels
//                            and the bottom bar hidden), and a name given sets it and closes the menu
// The menu's own Scaleform (racesex_menu.swf, RaceSexPanels) calls the game through its GameDelegate: the Done
// button's click calls "ConfirmDone" (the game then asks to finish and opens the name entry), and the name entry calls
// "ChangeName" (with the name, or with nothing when Tab cancels it). Done by its key (R) never passes through the
// movie: the menu's own input handler (RaceSexMenu is a MenuEventHandler) opens the "Finish and name your character?"
// message box itself. So each mode wraps the two callbacks in the menu's FxDelegate when the menu opens, and in shape
// mode a message box that opens over the race menu is closed with the menu (core/naming.h decides). The name entry is
// opened by the panels' own ShowTextEntry and ShowTextEntryField, as the game opens it, with everything else of the
// menu hidden. A closing act ends the mode, so any later race menu is Skyrim's own.
// No address, hook or offset: the menus' callback tables, their movies and the menu open event only.
#include "pch.h"

#include "naming.h"

using namespace argonia::naming;

namespace {

constexpr auto kPanels = "_root.RaceSexMenuBaseInstance.RaceSexPanelsInstance";

std::atomic<Mode> g_mode{ Mode::off };
RE::FxDelegateHandler::CallbackFn* g_confirmDone = nullptr;
RE::FxDelegateHandler::CallbackFn* g_changeName = nullptr;

void Close() {
  if (auto* q = RE::UIMessageQueue::GetSingleton())
    q->AddMessage(RE::RaceSexMenu::MENU_NAME, RE::UI_MESSAGE_TYPE::kHide, nullptr);
}

// the game's "Finish and name your character?" box: never drawn, closed unanswered, and the race menu with it
void CloseMessageBox() {
  auto box = RE::UI::GetSingleton()->GetMenu(RE::MessageBoxMenu::MENU_NAME);
  if (box && box->uiMovie) box->uiMovie->SetVisible(false);
  if (auto* q = RE::UIMessageQueue::GetSingleton())
    q->AddMessage(RE::MessageBoxMenu::MENU_NAME, RE::UI_MESSAGE_TYPE::kHide, nullptr);
  Close();
}

// the name entry opened alone: the panels told to show it (as the game does after Done), everything else hidden
void OpenNameEntry(RE::GFxMovieView* movie) {
  if (!movie) return;
  RE::GFxValue yes(true);
  movie->Invoke((std::string(kPanels) + ".ShowTextEntry").c_str(), nullptr, &yes, 1);
  for (auto part : { "_root.RaceSexMenuBaseInstance.CagetoryLockBaseInstance._visible",
                     "_root.RaceSexMenuBaseInstance.BottomBarInstance._visible",
                     "_root.RaceSexMenuBaseInstance.RaceSexPanelsInstance.PanelTwoNarrowInstance._visible",
                     "_root.RaceSexMenuBaseInstance.RaceSexPanelsInstance.PanelTwoWideInstance._visible",
                     "_root.RaceSexMenuBaseInstance.RaceSexPanelsInstance.RaceDescriptionInstance._visible" })
    movie->SetVariable(part, RE::GFxValue(false));
  movie->Invoke((std::string(kPanels) + ".ShowTextEntryField").c_str(), nullptr, nullptr, 0);
}

void ConfirmDone(const RE::FxDelegateArgs& a) {
  const Mode m = g_mode.load();
  const Act act = on_confirm_done(m);
  g_mode = after(m, act);
  if (act == Act::close) { Close(); return; }
  if (g_confirmDone) g_confirmDone(a);
}

void ChangeName(const RE::FxDelegateArgs& a) {
  const Mode m = g_mode.load();
  const bool named = a.GetArgCount() > 0 && a[0].IsString() && a[0].GetString() && *a[0].GetString();
  const Act act = on_change_name(m, named);
  g_mode = after(m, act);
  if (act == Act::reshow) {
    auto* movie = a.GetMovie();
    SKSE::GetTaskInterface()->AddUITask([movie] { OpenNameEntry(movie); });
    return;
  }
  if (g_changeName) g_changeName(a);
  if (act == Act::close_after) Close();
}

// the menu's callback table, wrapped once per opening (a menu instance holds its own table)
void Wrap(RE::IMenu* menu) {
  if (!menu || !menu->fxDelegate) return;
  auto& cbs = menu->fxDelegate->callbacks;
  if (auto* d = cbs.GetAlt("ConfirmDone"); d && d->callback != &ConfirmDone) { g_confirmDone = d->callback; d->callback = &ConfirmDone; }
  if (auto* d = cbs.GetAlt("ChangeName"); d && d->callback != &ChangeName) { g_changeName = d->callback; d->callback = &ChangeName; }
}

struct MenuSink : RE::BSTEventSink<RE::MenuOpenCloseEvent> {
  RE::BSEventNotifyControl ProcessEvent(const RE::MenuOpenCloseEvent* e, RE::BSTEventSource<RE::MenuOpenCloseEvent>*) override {
    if (!e || !e->opening || g_mode.load() == Mode::off)
      return RE::BSEventNotifyControl::kContinue;
    if (e->menuName == RE::MessageBoxMenu::MENU_NAME) {
      const Mode m = g_mode.load();
      const Act act = on_message_box(m, RE::UI::GetSingleton()->IsMenuOpen(RE::RaceSexMenu::MENU_NAME));
      g_mode = after(m, act);
      if (act == Act::close) CloseMessageBox();
      return RE::BSEventNotifyControl::kContinue;
    }
    if (e->menuName != RE::RaceSexMenu::MENU_NAME)
      return RE::BSEventNotifyControl::kContinue;
    auto menu = RE::UI::GetSingleton()->GetMenu(RE::RaceSexMenu::MENU_NAME);
    Wrap(menu.get());
    if (g_mode.load() == Mode::name && menu) {
      auto* movie = menu->uiMovie.get();
      SKSE::GetTaskInterface()->AddUITask([movie] { OpenNameEntry(movie); });
    }
    return RE::BSEventNotifyControl::kContinue;
  }
};
MenuSink g_sink;

void Shape(RE::StaticFunctionTag*) { g_mode = Mode::shape; }
void NameOnly(RE::StaticFunctionTag*) { g_mode = Mode::name; }

bool RegisterPapyrus(RE::BSScript::IVirtualMachine* vm) {
  vm->RegisterFunction("Shape", "ArgoniaNaming", Shape);
  vm->RegisterFunction("NameOnly", "ArgoniaNaming", NameOnly);
  return true;
}

}  // namespace

SKSEPluginLoad(const SKSE::LoadInterface* skse) {
  SKSE::Init(skse);
  SKSE::GetPapyrusInterface()->Register(RegisterPapyrus);
  SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* m) {
    if (m->type == SKSE::MessagingInterface::kDataLoaded) RE::UI::GetSingleton()->AddEventSink<RE::MenuOpenCloseEvent>(&g_sink);
  });
  return true;
}
