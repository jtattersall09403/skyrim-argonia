// The line under the header that says what of the place shown the game has (tools/places/studio/ingame.py gives the
// facts). The game is built from the place's committed files by the places build, and never from a variant draft:
// the open session's edits, a named save not yet finalised and committed changes not yet built are all in the studio
// and not in the game.
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;

// game: the server's {in_game, game_place, unfinalised: [{name, edits}], build_behind}; session: the open session's
// edit count; title: the place's title; gameTitle: the title of the place the game has. Returns '' when nothing differs.
export function gameLine(game, session, title, gameTitle) {
  if (!game) return '';
  if (!game.in_game) {
    return `This is a variant draft. The game has ${gameTitle || game.game_place}, not this draft: it reaches the game only `
      + `if you press "Use this version" and the next places build runs.`;
  }
  const parts = [];
  if (session > 0) {
    parts.push(`${plural(session, 'edit', 'edits')} shown here ${session === 1 ? 'is' : 'are'} not in the game yet. `
      + `Press "Save and finalise" when you are happy with them; the next places build then puts them in the game.`);
  }
  for (const s of game.unfinalised || []) {
    parts.push(`Your save "${s.name}" holds ${plural(s.edits, 'edit', 'edits')} that ${s.edits === 1 ? 'is' : 'are'} not in the game: `
      + `it was saved but not finalised.`);
  }
  if (game.build_behind && !session) {
    parts.push(`Finished changes to ${title} are in its files but not yet in the game: the next places build puts them there.`);
  }
  return parts.join(' ');
}
