# Elijah and the Fire from Heaven — effects

Two new effects in `unity/Assets/DoodLive/DavidGoliath/Fx/StoryFxElijah.cs` (manifest `fx.class` = `ElijahFx`, added
2026-11-30 afternoon: the borrowed `bush_fire` had a violet halo and was sized for a bush; `dust_puff` steam was brown);
the rest are existing `FxLibrary` ids or aliases in `assets/elijah/manifest.json` `fx.aliases` (merged into
`DGFxEffects.cs` by `tools/story/merge_packs.py`). Off-Unity check: `Preview~/run.sh elijah` compiles the real code
under .NET and renders `Preview~/fx_contact_elijah.png` (looked at: the fire roars up out of the beam, then settles to a
steady blaze over the whole wood; the steam rises white all round the trench).

| Id | Plays | Where (story.py) |
|---|---|---|
| `fire_from_heaven` | alias of `descend_light`: a bright beam down onto the altar | S10 on `carmel.lordAltar` |
| `altar_flash` | alias of `hit_flash`: one short flash as the fire lands | S10 |
| `altar_fire` | **new** (ElijahFx): roars up ~0.30 in the first second, then a steady blaze over the wood, a warm pool of light, sparks | S10-S11 |
| `steam_puff` | **new** (ElijahFx): white steam puffs rising all round the trench ring | S10 on `carmel.trench` |
| `sun_scorch`, `famine_haze` | the drought | S01 |
| `dust_road` | Elijah's dust on the path | S02 |
| `zzz`, `sweat_drops` | "maybe he's asleep", the tired prophets | S06 |
| `sunset_glow`, `dig_dirt` | evening, digging the trench | S07 |
| `water_pour`, `drips` | the three pourings | S08 |
| `prayer_glow` | Elijah's prayer | S09 |
| `golden_rays` | after the fire | S11 |
| `cloud_drift`, `storm_rain`, `heart_glow` | the rain and the ending | S12 |

To check on the device: `altar_fire` (bush_fire) must sit on top of the altar, not on the ground; `steam_puff` should
read as steam (pale), not dust: if `dust_puff` is brown, give the alias a tint or use `sparkle`.
