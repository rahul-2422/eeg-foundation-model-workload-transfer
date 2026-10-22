| model | mode | trainable params | ms/step (batch 64, bf16) | peak VRAM (GB) | est. seconds for a 20-epoch fit | val AUC after 40 steps (validation subjects only) |
|---|---|---|---|---|---|---|
| labram | lora | 154,203 | 21.1 | 0.4 | 15 | 0.545 |
| labram | full | 5,817,939 | 21.1 | 0.5 | 15 | 0.659 |
| cbramod | lora | 118,607 | 46.7 | 0.4 | 33 | 0.612 |
| cbramod | full | 4,924,603 | 45.4 | 0.5 | 32 | 0.616 |
| biot | lora | 75,927 | 14.8 | 0.3 | 10 | 0.507 |
| biot | full | 3,187,973 | 11.6 | 0.3 | 8 | 0.631 |
| reve | lora | 726,203 | 59.3 | 1.4 | 42 | 0.586 |
| reve | full | 69,192,195 | 83.2 | 2.7 | 58 | 0.677 |
