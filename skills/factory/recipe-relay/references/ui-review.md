# UI review

Only for a browser surface a person sees; otherwise skip and log `relay:`.

1. **Order.** Start the UI review after the fix and taste agent returns from
   step 3 of `./parallel.md`.
2. **Screenshots.** Tell the fix and taste agent, in its prompt, to do this
   once `code`'s checks pass. It clears the folder `{scratch}/ui-review/`,
   brings the change up the way the project already does, and screenshots every
   state of the changed surface the Acceptance Criteria name into that folder.
   Once the screenshots are saved, it stops what it brought up.
   When it cannot bring the surface up, its summary says `none: <reason>`: the
   verdict is `inconclusive`, and no reviewer starts.
3. **Review.** Load, read completely and execute `../../../quality/ui-review/SKILL.md` on
   the card, handing it the project rules from `../SKILL.md`.
4. **Route the result.** A `fail` verdict goes back to the fix agent, with the
   screenshots' paths, in a new fix and taste round, then a new review;
   do this at most twice. A third `fail` stops the run with
   `runStatus: needs-input`. An `inconclusive` verdict goes
   on the card with its reason, logged as `relay:`, and the run moves on to
   Plating.
