#pragma once
// The player's regeneration (owner, #124): health never regenerates by itself, and stamina comes back at a fixed number
// of points a second whatever its maximum, as in Dark Souls. Skyrim's rate actor values are a percentage of the maximum
// a second (StaminaRate 5 = 5% of maximum stamina a second, times StaminaRateMult/100, times the game setting
// fCombatStaminaRegenRateMult in a fight), so a fixed rate is the base StaminaRate set to points * 100 / maximum, set
// again whenever the maximum changes; the combat setting is set to 1 so a fight changes nothing. No engine types here.
namespace argonia::regen {

// The base StaminaRate (percent of maximum a second) that gives `per_second` points a second at maximum `max`.
inline double stamina_rate_for(double per_second, double max) { return max > 0.0 ? per_second * 100.0 / max : 0.0; }

// Points a second the engine's rule gives: maximum * rate/100 * mult/100, times the combat multiplier in a fight.
inline double points_per_second(double max, double rate, double mult, double combat_mult) {
  return max * rate / 100.0 * mult / 100.0 * combat_mult;
}

// A value is written only when it differs by more than this, so a steady state writes nothing.
inline bool differs(double a, double b) { return a - b > 1e-3 || b - a > 1e-3; }

}  // namespace argonia::regen
