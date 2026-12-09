// The pure logic of ArgoniaNaming: what the race menu's two callbacks do in each of the opening's two modes.
//   shape: a new game's race, face and body screen; Done closes it, with no "name your character" prompt
//   name:  Okeeh's question; the menu opens on its name entry alone, and a name given closes it
#pragma once

namespace argonia::naming {

// closing: the race menu is to close once the message box over it has gone (a modal box holds the menus under it)
enum class Mode { off, shape, name, closing };

// pass: the game's own callback runs; close: the menu closes and the game's callback does not run; close_box: the
// message box over the race menu is closed by force, and the race menu after it, once the box has gone;
// close_after: the game's callback runs (the name is set), then the menu closes; reshow: the name entry opens again
enum class Act { pass, close, close_after, reshow, close_box };

// Done clicked (the menu's ConfirmDone, the Done button's click in the movie): in shape mode the menu closes at once
constexpr Act on_confirm_done(Mode m) { return m == Mode::shape ? Act::close : Act::pass; }

// Done by its key (R, or the pad's button) is the game's own input handler, not the movie, and goes straight to the
// "Finish and name your character?" box: in shape mode a message box opening over the race menu is that box. The box
// is modal and always open, so a plain hide leaves it up (unseen) and the race menu under it with it: the box is
// closed by force first, and the race menu when the box's close is seen
constexpr Act on_message_box(Mode m, bool race_menu_open) {
  return m == Mode::shape && race_menu_open ? Act::close_box : Act::pass;
}

// a menu closed: the box's close, while closing, closes the race menu
constexpr Act on_menu_closed(Mode m, bool was_message_box) {
  return m == Mode::closing && was_message_box ? Act::close : Act::pass;
}

// the name entry left (the menu's ChangeName): with a name, it is set and the menu closes; cancelled (Tab), the entry
// opens again, as the player has yet to give a name
constexpr Act on_change_name(Mode m, bool has_name) {
  if (m != Mode::name) return Act::pass;
  return has_name ? Act::close_after : Act::reshow;
}

// the mode once an act has run: a closing act ends the mode, so a later race menu (the console's) is Skyrim's own
constexpr Mode after(Mode m, Act a) {
  if (a == Act::close_box) return Mode::closing;
  return a == Act::close || a == Act::close_after ? Mode::off : m;
}

}  // namespace argonia::naming
