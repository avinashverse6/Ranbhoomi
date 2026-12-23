# Ranbhoomi

Offline historical fantasy battle royale in development. Version 0.6.1-dev opens match setup for six warriors. Survive five rivals as the turquoise ring closes to a two-metre radius over 90 seconds. Move toward the centre to avoid eight damage each second outside the ring.

Go through the north gate to explore grain fields, a footbridge, cottages and supply caches. The shrinking circle moves south toward the courtyard.

## Play

Open Layout from setup or Pause. Drag an action within the outlined area, avoiding other buttons. Done saves locally. Reset restores the defaults. FPS + ms enables a local timing display. See [offline phone checks](DEVICE_QA.md).

Tap a setting to cycle its values. Arun, Tara and Veer have different colours and identical combat stats. The north-up map marks the safe circle in cyan, your view in white and rivals within 12 metres in red. Switch the map off or use smaller controls in Pause. Music and effects have independent levels.

Choose Scout, Warrior or Veteran, set camera sensitivity and effects volume, then tap Enter battle or press Enter. Difficulty changes rival speed, damage and wind-up. Use Pause or Escape for mid-match settings. Pack or I opens your collected weapons, and Q cycles them. Hold Shift while moving or drag the joystick past its rim to sprint until stamina runs low. Settings are stored locally.

Open project.godot in Godot 4.8 stable and press F5. Use WASD and drag with the left mouse button to look. On Android hold the left half and slide to move, then drag the right half with another finger to orbit. Lift to stop.

Face enemies with the camera. Use J for Cut, K for Heavy, hold L for Guard, and press Space to Roll. On touch use the four labeled buttons. Raised blades warn of incoming attacks. Guard consumes stamina on impact. Roll while moving to evade or stand still to roll backwards. The green bar shows health and amber shows stamina. Tap after the match or press R to restart.

F jumps, C toggles crouch, E toggles zoom with a bow. Tap Jump, Low and Aim on mobile. Fire or Heavy launches a moving arrow with unlimited ammunition. Two rivals carry bows. Move sideways or guard when they draw. Shields reduce stamina spent guarding. Find a bow near the north gate or the stream. Other pickups include Gada, Katar, Axe and Dagger.

Walk over diamonds to equip gear or loot fallen rivals. Gold equips a heavier Khanda, green equips a longer spear, blue grants 40 armour and red restores up to 30 health. Armour absorbs melee damage only. The match summary records survival time, eliminations and pickups. Total matches, wins and eliminations stay on your device.

For a test APK open [Actions](https://github.com/avinashverse6/Ranbhoomi/actions), choose a successful Android survival build, download Ranbhoomi-armv7, Ranbhoomi-arm64 or Ranbhoomi-universal and extract it. Use armv7.apk for a 32-bit Android installation such as the target M02s, arm64.apk for 64-bit Android or universal.apk for either ARM system. Builds use temporary test signatures. Different runs may require uninstalling the earlier test app, which erases local app data.

See [development](DEVELOPMENT.md), [roadmap](ROADMAP.md), [limitations](KNOWN_ISSUES.md), [performance](PERFORMANCE.md) and [licenses](ASSET_LICENSES.md).
