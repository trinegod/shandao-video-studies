# Independent production review

## Script and recovery review

An independent agent reviewed the supplied renderer, frame tools, finisher, exporter and verifier. Frame counts and assembly timing are consistent with the 84-second assignment. The review identified missing boundary proof positions, shallow interrupted-PNG validation, and the need to explicitly verify a newly generated loop-check movie. The extra boundary proofs were rendered, a separate strong PNG validator was added, and the collector runs the loop verifier explicitly.

The supplemental collector was re-reviewed after adding a nonblocking local lock, exact job settings/frame ranges/source SHA assertions, and a requirement for all five studies plus successful remote completion before assembly. It refuses an existing export destination so partial or previous exports are preserved for reviewed recovery. No private key, token or password is embedded in the reviewed files.

Transfer errors deliberately stop collection without affecting the remote renderer or already copied frames. Check the logs and actual job state before restarting. Do not submit a duplicate remote master: the current job runs one renderer, while its `pgrep` overlap check is not an atomic lock for concurrent launchers.

## Visual proof review

The reviewer inspected all eight storyboard pages and the actual still proofs. No material mismatch or artifact was found in the bottle rim/leaf, train-window corners/parcel, calico paws/contact, character eye/glass/hand/hair, or mountain train/bridge geometry.

The reviewer inspected all eight matched decoded frames for Studies 03 and 05 at both 12 and 24 samples, and all eight 24-sample Study 06 frames. Main-agent review inspected all eight baseline Study 06 frames. No concrete artifact or meaningful visible improvement justified increasing the sample count. Window borders, rooflines, wires, stationary parcel, character features, reflected train, rails and bridge edges stayed intact.

Video-tool sequence samples were 540–720 pixels wide at 24 fps timestamps. This is sequential decoded-frame inspection rather than human real-time playback. Full-size PNG stills were also inspected separately. Audio was not perceptible to the model; timing, continuity and clipping are checked numerically and the final loop movie is supplied for listening.

## Release verification requirements

Verify final source commit and private repository visibility. Tie the release to that commit and compare all uploaded media digests against local files. Regenerate delivery SHA-256 checksums after adding the final validation report. These checks are not implied by creating an empty repository or passing rendering proofs.

## Workflow reference

The referenced [pstack project](https://github.com/cursor/plugins/tree/main/pstack) documents Cursor-specific installation and orchestration. No pstack SKILL.md was found in the local Codex/agent skill roots, and native Codex compatibility was not established, so no pstack plugin or Cursor command was installed or invoked. Its evidence-first workflow informed the source inspection, measurable completion criteria, focused helper changes, independent review, and runtime verification recorded here.
