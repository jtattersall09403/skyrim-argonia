// The recorder: walks one station's steps against the game's state, read on the main thread by the caller.
// A step waits for its `when` at the player's own pace; once it holds, every `expect` must hold within the step's
// settle time, read again each tick (no guessed wait). It ends PASS when every step passed, or FAIL with the first
// mismatch in plain words. Every step's wanted and actual state goes to the log, one line a check.
#pragma once

#include <algorithm>
#include <functional>
#include <string>
#include <vector>

#include "expect.h"

namespace argonia::recorder {

// The game's state for a check, as the word the check wants ("shown", "yes", "20", a form, ...).
// The game side answers each kind from CommonLibSSE; the tests answer from a table.
using Read = std::function<std::string(const Check&)>;

// The wanted value of a check as its words say it.
inline std::string wanted(const Check& c) {
  switch (c.kind) {
    case Kind::Stage: return std::string(op_word(c.op)) + " " + std::to_string(c.want_n);
    case Kind::Items: return std::string(op_word(c.op)) + " " + std::to_string(c.want_n);
    case Kind::Done: return "done";
    default: return c.args.back();
  }
}

inline bool holds(const Check& c, const std::string& actual) {
  if (c.kind == Kind::Stage || c.kind == Kind::Items) {
    auto n = number(actual);
    if (!n) return false;
    return c.op == Op::Eq ? *n == c.want_n : c.op == Op::Ge ? *n >= c.want_n : *n <= c.want_n;
  }
  if (c.kind == Kind::Done) return actual == "done";
  if (c.kind == Kind::Alias && c.args.back() == "filled") return !actual.empty() && actual != "empty";
  return actual == c.args.back();
}

// A mismatch in the owner's words: what should be so, and what is.
inline std::string plain(const Check& c, const std::string& actual) {
  const auto& a = c.args;
  switch (c.kind) {
    case Kind::Stage: return "the quest " + a[0] + " should be at stage " + wanted(c) + ", but it is at " + actual;
    case Kind::Done: return "stage " + a[1] + " of " + a[0] + " should have been set, but it has not";
    case Kind::Objective: return "objective " + a[1] + " of " + a[0] + " should be " + a[2] + ", but it is " + actual;
    case Kind::Alias: return "the quest " + a[0] + "'s " + a[1] + " should be " + (a[2] == "filled" || a[2] == "empty" ? a[2] : "filled with " + a[2]) + ", but it is " + (actual.empty() ? "empty" : actual);
    case Kind::Items: return (a[0] == "player" ? std::string("you") : a[0]) + " should hold " + wanted(c) + " of " + a[1] + ", but " + (a[0] == "player" ? "hold " : "holds ") + actual;
    case Kind::Package: return a[0] + " should be running package " + a[1] + ", but runs " + (actual.empty() ? "none" : actual);
    case Kind::Spell: return "you should " + std::string(a[1] == "known" ? "know " : "not know ") + a[0] + ", but you " + (actual == "known" ? "do" : "do not");
    case Kind::Enabled: return a[0] + " should be " + (a[1] == "yes" ? "there" : "gone") + ", but it is " + (actual == "yes" ? "there" : "gone");
    case Kind::Quest: return "the quest " + a[0] + " should be " + a[1] + ", but it is " + actual;
  }
  return c.text;
}

enum class Status { Waiting, Settling, Pass, Fail };

class Walk {
 public:
  explicit Walk(Station s) : station_(std::move(s)) {}

  // One tick at time `now` (seconds). Returns the station's status after it.
  Status tick(double now, const Read& read) {
    if (status_ == Status::Pass || status_ == Status::Fail) return status_;
    const Step& s = station_.steps[index_];
    if (status_ == Status::Waiting) {
      for (const auto& c : s.when)
        if (!holds(c, read(c))) return status_;
      status_ = Status::Settling;
      started_ = now;
      log("step " + std::to_string(s.number) + " began: " + s.does);
    }
    std::vector<std::string> actual;
    const Check* miss = nullptr;
    std::string miss_actual;
    for (const auto& c : s.expect) {
      actual.push_back(read(c));
      if (!miss && !holds(c, actual.back())) { miss = &c; miss_actual = actual.back(); }
    }
    if (miss && now - started_ < s.settle) return status_;
    for (std::size_t i = 0; i < s.expect.size(); ++i)
      log("step " + std::to_string(s.number) + " " + (holds(s.expect[i], actual[i]) ? "ok  " : "FAIL") + " " +
          s.expect[i].text + " | wanted " + wanted(s.expect[i]) + " | actual " + (actual[i].empty() ? "none" : actual[i]));
    if (miss) {
      status_ = Status::Fail;
      first_mismatch_ = "Step " + std::to_string(s.number) + " (" + s.does + "): " + plain(*miss, miss_actual) + ".";
      log("FAIL " + first_mismatch_);
      return status_;
    }
    if (++index_ == station_.steps.size()) {
      status_ = Status::Pass;
      // a station with steps judged by eye is recorded, never passed: only the walker's hand record proves it
      log((station_.eye.empty() ? "PASS " : "RECORDED ") + station_.id);
    } else {
      status_ = Status::Waiting;
    }
    return status_;
  }

  // What the owner sees on screen.
  std::string banner() const {
    switch (status_) {
      case Status::Pass: {
        if (station_.eye.empty()) return "PASS: " + station_.title;
        std::string b = "RECORDED (not yet a pass): " + station_.title + ". Still to judge by eye:";
        for (const auto& e : station_.eye) b += " " + e + ".";
        return b;
      }
      case Status::Fail: return "FAIL: " + station_.title + ". " + first_mismatch_;
      default: return station_.title + ": step " + std::to_string(station_.steps[index_].number) + " of " +
                      std::to_string(station_.steps.size()) + ", " + station_.steps[index_].does;
    }
  }

  const std::vector<std::string>& lines() const { return lines_; }
  const std::string& first_mismatch() const { return first_mismatch_; }
  const Station& station() const { return station_; }

 private:
  void log(const std::string& l) { lines_.push_back(station_.id + " " + l); }

  Station station_;
  std::size_t index_{0};
  Status status_{Status::Waiting};
  double started_{0};
  std::string first_mismatch_;
  std::vector<std::string> lines_;
};

// The walk's clock: seconds of play, which stand still while a menu pauses the game. A step's settle time is
// counted on it, so a stage whose fragment waits on a message box (or the console held open) is read once the
// player has answered, and no verdict box is raised over another box. The game runs the recorder's tick a few
// times a second while it plays and not at all while a menu holds it, so a gap longer than `max_step` between
// two ticks is time the game stood still, never play.
struct PlayClock {
  double played{0};
  double last{-1};
  double max_step{0.5};
  double advance(double now, bool paused) {
    if (last >= 0 && !paused && now > last) played += (std::min)(now - last, max_step);
    last = now;
    return played;
  }
};

// The log's file name for a walk of a station (the Saves folder's sync carries ArgoniaProof-* to the pool).
inline std::string log_name(const std::string& station, const std::string& utc_stamp) {
  return "ArgoniaProof-" + station + "-" + utc_stamp + ".log";
}

}  // namespace argonia::recorder
