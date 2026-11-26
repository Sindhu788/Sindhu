# Emulator gate: after  (PASS)

| check | result | detail |
|---|---|---|
| 0 install the debug APK | PASS | Performing Streamed Install
Success |
| A1 first launch reaches the PIN screen | PASS | 17.9 s from launch |
| A2 splash ends and the pairing screen appears (within 15 s on screen after the PIN) | PASS | 5.2 s (screen read; in-app splash is checked in Z) |
| A3 pairing works and Home opens (demo data) | PASS | 17.1 s |
| A3b Home data came from the demo server only | PASS | demo server log has the Home request |
| A4 rotate: app stays up and Home is still shown | PASS |  |
| A5 back button: no crash (app closes or stays calmly) | PASS | mCurrentFocus=null |
| A6 kill and restart: still paired, PIN then Home (screen read) | PASS | 27.5 s from launch, 8.9 s from the PIN screen |
| A7 offline: restart reaches Home on saved data (screen read) | PASS | 28.6 s from launch |
| A7b offline message is shown | PASS | 3.1 s after Home |
| B1 sleeping server: splash ends and pairing appears (the 'stuck on splash' case), screen read within 15 s | PASS | 8.1 s |
| B2 sleeping server: calm 'server waking up' note on the pairing screen | PASS | 2.6 s |
| Z no crash or ANR of the SINDHU app in the log | PASS | 0 lines |
| Z splash end in the app log is within 5 s | PASS | [3643, 2949, 2131, 3174] ms |

numbers: `{"A_launch_to_pin_screen_s": 17.9, "A_splash_to_pairing_s": 5.2, "A_pair_to_home_s": 17.1, "A_restart_launch_to_home_s": 27.5, "A_restart_pin_to_home_s": 8.9, "A_offline_banner_s": 3.1, "B_launch_to_pin_screen_s": 16.3, "B_splash_to_pairing_s": 8.1, "splash_end_ms_logged": [3643, 2949, 2131, 3174]}`

- welcome pages skipped with the Skip button
