# OMR pilot: accuracy on public-domain BGA pages

Scored against checked transcriptions (see scripts/evaluation/omr_benchmark.py for the method).

| Page | Engine | Status | Recall | Precision | Onsets right | Voices found / expected | Seconds |
|---|---|---|---|---|---|---|---|
| 772-p1 | audiveris | ok | 89.4% | 90.2% | 97.6% | 7 / 2 |  |
| 772-p1 | homr | ok | 100.0% | 100.0% | 98.9% | 2 / 2 |  |
| 772-p1 | oemer | ok | 52.4% | 22.8% | 45.9% | 6 / 2 | 433.1 |
| 795-p12 | audiveris | ok | 95.4% | 96.0% | 97.6% | 9 / 3 |  |
| 795-p12 | homr | ok | 99.3% | 99.3% | 99.3% | 4 / 3 |  |
| 795-p12 | oemer | ok | 71.0% | 23.1% | 58.6% | 6 / 3 | 405.8 |
| 795-p13 | audiveris | ok | 92.9% | 93.9% | 96.1% | 10 / 3 |  |
| 795-p13 | homr | ok | 96.5% | 96.5% | 96.3% | 6 / 3 |  |
| 847-p8 | audiveris | ok | 36.3% | 39.4% | 40.9% | 13 / 3 |  |
| 847-p8 | homr | ok | 100.0% | 100.0% | 97.7% | 6 / 3 |  |
| 847-p8 | oemer | ok | 42.4% | 24.6% | 52.1% | 6 / 3 | 445.2 |
| 847-p9 | audiveris | ok | 94.9% | 90.9% | 95.1% | 11 / 3 |  |
| 847-p9 | homr | ok | 100.0% | 100.0% | 98.1% | 5 / 3 |  |
| 870-p3 | audiveris | ok | 36.7% | 27.2% | 58.1% | 16 / 9 |  |
| 870-p3 | homr | ok | 99.1% | 99.1% | 86.4% | 7 / 9 |  |
| 870-p4 | audiveris | ok | 66.2% | 42.3% | 54.7% | 23 / 9 |  |
| 870-p4 | homr | ok | 99.8% | 99.5% | 99.5% | 4 / 9 |  |
| 870-p5 | audiveris | ok | 63.5% | 54.2% | 49.8% | 21 / 9 |  |
| 870-p5 | homr | ok | 100.0% | 92.8% | 99.4% | 6 / 9 |  |
| 870-p6 | audiveris | ok | 33.5% | 44.9% | 34.0% | 13 / 4 |  |
| 870-p6 | homr | ok | 99.6% | 99.8% | 99.6% | 6 / 4 |  |
| 870-p6 | oemer | ok | 35.9% | 5.5% | 25.9% | 6 / 4 | 447.8 |
| 870-p7 | audiveris | ok | 77.4% | 50.6% | 40.8% | 16 / 4 |  |
| 870-p7 | homr | ok | 99.0% | 99.8% | 98.8% | 6 / 4 |  |
| 1080-p3 | audiveris | ok | 71.8% | 24.3% | 63.0% | 11 / 4 |  |
| 1080-p3 | homr | ok | 97.2% | 87.6% | 99.3% | 4 / 4 |  |
| 1080-p3 | oemer | failed | | | | | 402.8 |
| 1080-p4 | audiveris | ok | 30.0% | 6.8% | 27.6% | 11 / 4 |  |
| 1080-p4 | homr | ok | 62.9% | 62.9% | 86.3% | 4 / 4 |  |
| 1080-p5 | audiveris | ok | 31.3% | 7.6% | 22.9% | 12 / 4 |  |
| 1080-p5 | homr | ok | 84.0% | 52.1% | 92.3% | 4 / 4 |  |
| 1079-p3 | audiveris | ok | 65.7% | 77.7% | 57.9% | 12 / 3 |  |
| 1079-p3 | homr | ok | 99.5% | 99.7% | 99.2% | 6 / 3 |  |
| 1079-p3 | oemer | ok | 90.0% | 90.0% | 80.1% | 6 / 3 | 389.4 |
| 1079-p4 | audiveris | ok | 79.8% | 68.5% | 58.1% | 16 / 3 |  |
| 1079-p4 | homr | ok | 100.0% | 100.0% | 100.0% | 6 / 3 |  |
| chorales-bga39-p3 | audiveris | ok | 77.3% | 75.7% | 96.5% | 4 / 4 |  |
| chorales-bga39-p3 | homr | ok | 100.0% | 100.0% | 99.7% | 4 / 4 |  |
| chorales-bga39-p3 | oemer | failed | | | | | 444.0 |
| chorales-bga39-p4 | audiveris | ok | 97.9% | 97.9% | 99.5% | 4 / 4 |  |
| chorales-bga39-p4 | homr | ok | 100.0% | 100.0% | 99.5% | 4 / 4 |  |
| chorales-bga39-p5 | audiveris | ok | 77.0% | 39.1% | 90.3% | 6 / 4 |  |
| chorales-bga39-p5 | homr | ok | 83.1% | 72.7% | 97.2% | 4 / 4 |  |
| 1048-p3 | audiveris | ok | 42.4% | 8.8% | 67.3% | 28 / 10 |  |
| 1048-p3 | homr | ok | 70.6% | 68.6% | 85.5% | 10 / 10 |  |
| 1048-p3 | oemer | failed | | | | | 481.1 |
| 1048-p4 | audiveris | ok | 23.0% | 4.3% | 60.4% | 33 / 10 |  |
| 1048-p4 | homr | ok | 80.3% | 59.8% | 91.4% | 10 / 10 |  |
| 988-p1 | audiveris | ok | 32.8% | 44.0% | 44.0% | 14 / 16 |  |
| 988-p1 | homr | ok | 99.1% | 99.3% | 92.5% | 7 / 16 |  |
| 988-p1 | oemer | ok | 62.8% | 33.1% | 41.6% | 6 / 16 | 253.4 |

## Mean by engine

| Engine | Pages ok | Recall | Precision | Onsets right |
|---|---|---|---|---|
| audiveris | 21/21 | 62.6% | 51.6% | 64.4% |
| homr | 21/21 | 93.8% | 90.0% | 96.0% |
| oemer | 6/9 | 59.1% | 33.2% | 50.7% |
