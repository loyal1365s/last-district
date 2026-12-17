# Last District • Harbor Reborn / Night Tide
Windows x64 development preview. Extract the entire folder and start LastDistrict.exe beside LastDistrict.pck. The binary is unsigned. No editor or network needed. Select Language for Persian. New game creates a checkpoint after confirmation if one exists. Continue restores it.

## Controls and route
WASD run, Ctrl walk, Shift sprint, Space jump or brake. Mouse look, Q swap shoulder, hold right mouse to aim, left fire, R reload. 1 unarmed, 2 pistol, 3 SMG. E drive or exit at low speed. W/S forward and reverse, A/D steer. F interact. M map, minus/equals zoom. Esc pause or close map. F5 save. Settings buttons cycle values. The map is north up. Gold marks the objective.

1. Find Sam just north-west of spawn. Stand close on foot and press F.
2. Enter the relay car near the central road. Drive north along the centre to the clear strip beyond the last sheds, then east to the marked customs yard. Stop near the gold marker and exit.
3. Pick a weapon. Aim at the three moving red-lit drones. Each takes two pistol hits or four SMG hits. Avoid standing nearby under fire. If ammunition runs out, reload the yard checkpoint via the title screen.
4. Approach the recorder on foot and press F. Drive or walk southwest to the waterfront. Deliver the recording to Roya using F.

## راهنمای سریع
بسته را کامل استخراج کنید. در منوی اصلی زبان را تغییر دهید. با کلیدهای حرکت به سام نزدیک شوید و F بزنید. با E سوار خودرو شوید. از خیابان مرکزی به شمال بروید و بعد از آخرین انبار به شرق بپیچید. دایرهٔ طلایی روی نقشه مقصد است. با فاصله ترمز کنید و در سرعت کم پیاده شوید.

کلید ۱ دست خالی، ۲ تپانچه و ۳ مسلسل است. با راست‌کلیک هدف بگیرید و با چپ‌کلیک شلیک کنید. با R خشاب را عوض کنید. سه پهپاد را از کار بیندازید. با F نوار را بردارید و در ساحل غربی به رویا تحویل بدهید. با M نقشه و با Esc منوی توقف را باز کنید. F5 ذخیره می‌کند. هنگام شروع بازی جدید، تأیید جایگزینی ذخیره را با دقت بخوانید.

## Story proposal for review
The Second Siren. Nila, a former emergency relay driver, hears evidence of civilians at a supposedly evacuated pier. Dispatcher Sam identifies the car that wakes the customs network. Nila must disable surveillance drones and recover an emergency recording before Roya can broadcast it. The car triggers the encounter electronically. No physical gate animation. This is a proposed continuity, not approved canon.

## Engineering
Night.tscn and reborn/night.gd coordinate the session, animation, interaction and shooting. runner.gd and orbit.gd extend the original lab controllers. quay.gd creates the district. car.gd manages the physics coupe. interface.gd creates localized controls, HUD and map from words.json. mixer.gd routes original loops and voices. story.gd validates the v2 checkpoint. Harbor Reborn uses its own user directory, tide2.json and display.cfg. No import from v0.1 or changes to its saves. No public release.

## Validation scope
Run godot --headless --editor --import then godot --headless --script night_test.gd -- --test-night. Use the debug editor binary. The probe positions the actor and vehicle at interaction points, aims directly at drone positions, and uses an isolated checkpoint. It is not a timed traversal. Alpha collision checks use godot --headless --fixed-fps 60 --script course_test.gd.

Keep GL Compatibility pending GPU comparison. No measured RTX FPS, VRAM, native Windows execution, 30-minute soak, screenshot, Persian typography signoff, mix review or human playtime. Check hand orientation, car clearances, rapid menu switching, map zoom and obstacle occlusion manually. Development limitations include short linear mission, simplified animated crowds and drone damage, decorative inaccessible pier extensions, no interiors or traffic simulation, no final character wardrobe, limited gun profiles and transitional animation. No claim of 10–15 minutes.
