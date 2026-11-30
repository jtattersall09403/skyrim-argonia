// What a pen or mouse press does under the Select tool, before any lasso: a person under it is picked and dragged
// (people.js), else a quest thing's pin or figure is picked and dragged by the quest tool's own hands (quests.js),
// else the press is the lasso's (tools.js). A drag of a quest thing ends in the quest tool with its panel open.
export class SelectPress {
  constructor(app, tools) { this.app = app; this.tools = tools; this.quest = false; }
  // true when the press is taken (a person or a quest thing); false leaves it to the lasso
  down(e) {
    const a = this.app;
    // a quest thing whose own shape is under the press comes first (a quest person standing by a place person)
    if (a.quests.pick(e) && a.quests.hit === 'ray' && a.quests.tool.down(e)) { this.quest = true; return true; }
    if (a.people.dragStart(e)) return true;
    if (a.quests.tool.down(e)) { this.quest = true; return true; }
    return false;
  }
  move(e) {
    const a = this.app;
    if (a.people.drag) { a.people.dragMove(e); return true; }
    if (this.quest) { a.quests.tool.move(e); return true; }
    return false;
  }
  up(e) {
    const a = this.app;
    if (this.quest) { this.quest = false; a.quests.tool.up(e); this.tools.use('quests'); a.panels.open('quests'); return true; }
    if (a.people.drag) {
      const d = a.people.drag;
      if (Math.hypot(d.at[0] - d.from[0], d.at[1] - d.from[1]) < 8) a.people.drag = null; else a.people.dragEnd();
      return true;
    }
    return false;
  }
  cancel(e) {
    const a = this.app;
    if (this.quest) { this.quest = false; a.quests.tool.cancel(e); }
    if (a.people.drag) { a.people.drag = null; a.people.refresh(); }
  }
}
