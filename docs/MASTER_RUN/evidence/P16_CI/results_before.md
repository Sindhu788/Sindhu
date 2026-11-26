# Emulator gate: before  (FAIL)

| check | result | detail |
|---|---|---|
| 0 install the debug APK | PASS | Performing Streamed Install
Success |
| A1 first launch reaches the PIN screen | FAIL | None s from launch |
| A2 PIN set | FAIL | could not read or tap the PIN screens |
| B1 sleeping server: PIN set | FAIL | could not read or tap the PIN screens |
| Z no crash or ANR of the SINDHU app in the log | PASS | 0 lines |

numbers: `{"A_launch_to_pin_screen_s": null, "B_launch_to_pin_screen_s": null, "splash_end_ms_logged": []}`

- no SINDHU_GATE splash line in the log (old code has none): timing comes from the screen reads only
