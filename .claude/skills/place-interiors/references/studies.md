# Studies

A study is a generated picture of a view of the place, furnished or dressed over a still of it as it is built. It is made while the whole place is planned, once,
for each key overall view (its way in, a street, a selling court, the water's edge; indoors the great room each building is known by): the fewest that
cover them, seldom more than four outdoors, whole scenes and never one piece at a time. It is inspiration for composition, grouping, fullness and what hangs on the walls, never a list of what must be there: a thing in it
that we do not hold, or that nobody of the place would use, stays out. The place's `design.md` says which rooms and spaces each is the measure for and what to take
from it; one with no study of its own is brought to the detail of its kind's. A view the kit's own studies cover gets none. Gideon's `design.md` is the model.

    python -m tools.places study <place> in <room> --plan <plan.md> --whole <whole-plan.md> --pieces <held.md> --view <view>
    python -m tools.places study <place> in exterior --view "eye x,y,z:target x,y,z"

- The tool writes each prompt from the plan's own sections in plain words, never our notes (no rules, sources or ids). The whole place's are four short ones: "The
  whole place" (what it is and its state now, and by whom), "Who comes", "Since its makers" (what has happened to it) and "Mood"; the space's own is
  "In plain words" (two or three sentences: this space, whose, what happens there).
- Every fire and lamp its users would have burning is said lit, or the plan's "Light" says why it is dark. A carried room is studied as carried (`--as-carried`).
- Outdoors the still is from one eye-height stand on a way into the space, with what is built filling most of it: from bare ground or sky the
  picture invents the whole place and is no study.
- The image model is `google/nano-banana-3/edit`, by the fal tools and within the credit the owner gave: each image put up once (`upload_file` with
  `prepare_upload`, then `curl --upload-file` to the signed url), every view's prompt in one `submit_jobs`, read with one `wait_for_jobs`, each result
  fetched beside its prompt. Never one `run_model` an image: each answer costs about 20k tokens. Studies are working files outside the repository, never committed.
- Judge each key overall view before anything is taken from it: is it great by the owner's taste, or only pleasant, and can it be built? One that
  falls short is made again with its prompt changed at the fault, at most three times in all. After that it is dropped: you design that view
  yourself, and make studies only of smaller parts of it, over stills of what is built. One that passed is never made again. Where the owner gave
  art of his own for the place, that is the start and outranks every study.
- Read each in enlarged tiles and write what it shows as relations, never as places (a generated picture bends the room): which group stands on which
  wall, what stands beside what and on what, what faces the door or the fire. Those relations go into the lists.
- While the place is furnished a study is read only through those lists: a room is finished by its counts and the checks in code. At the place's end
  (place-interiors, step 9) each view that has a study is drawn once and held against it by a fresh `reader` that did not furnish it, with
  `tools/closeup.py` from a checkout of the kit repository: `cut <dir> <study> <still>`, then the reader names what each of the study's twelve
  squares shows and where our still shows that thing, `pair <dir>` lays the two side by side enlarged, and the reader judges the whole and every
  pair. A view is done at 95 per cent of the study's quality and detail, over the whole and its squares. Likeness is not scored: what is odd in
  the study, or that we made otherwise on purpose, is not counted, with the reason. What falls short is cured as a fault of the sample is, and only its squares are read again.
