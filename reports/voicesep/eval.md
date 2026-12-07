# Automatic voice separation: evaluation

Open (Mutopia) transcriptions re-voiced by `bachcorpus.voicesep`, scored against restricted kern
voice labels used only as an answer key. Score = share of matched notes whose voice agrees with
the answer key under the best voice mapping. Defaults were tuned on inventions and sinfonias;
fugues were held out.

| Group | Movements | Engraved voices (mean) | Separated (mean) | Separated (min) |
|---|---|---|---|---|
| Inventions (BWV 772-786) | 15 | 0.999 | 0.995 | 0.932 |
| Sinfonias (BWV 787-801) | 15 | 0.963 | 0.993 | 0.919 |
| WTC fugues (held out) | 8 | 0.837 | 0.866 | 0.754 |

| BWV | Voices | Notes | Engraved | Separated | One-to-one |
|---|---|---|---|---|---|
| 772 | 2 | 467 | 1.000 | 0.996 | yes |
| 773 | 2 | 656 | 1.000 | 1.000 | yes |
| 774 | 2 | 509 | 1.000 | 1.000 | yes |
| 775 | 2 | 454 | 1.000 | 1.000 | yes |
| 776 | 2 | 732 | 1.000 | 1.000 | yes |
| 777 | 2 | 577 | 1.000 | 1.000 | yes |
| 778 | 2 | 481 | 1.000 | 1.000 | yes |
| 779 | 2 | 598 | 1.000 | 0.997 | yes |
| 780 | 2 | 599 | 1.000 | 1.000 | yes |
| 781 | 2 | 460 | 1.000 | 1.000 | yes |
| 782 | 2 | 577 | 1.000 | 1.000 | yes |
| 783 | 2 | 692 | 0.991 | 1.000 | yes |
| 784 | 2 | 572 | 1.000 | 0.932 | yes |
| 785 | 2 | 594 | 1.000 | 1.000 | yes |
| 786 | 2 | 477 | 1.000 | 1.000 | yes |
| 787 | 3 | 599 | 0.938 | 1.000 | yes |
| 788 | 3 | 779 | 0.999 | 0.919 | yes |
| 789 | 3 | 707 | 0.963 | 0.999 | yes |
| 790 | 3 | 630 | 1.000 | 1.000 | yes |
| 791 | 3 | 476 | 1.000 | 1.000 | yes |
| 792 | 3 | 546 | 0.916 | 1.000 | yes |
| 793 | 3 | 758 | 0.941 | 1.000 | yes |
| 794 | 3 | 587 | 0.974 | 1.000 | yes |
| 795 | 3 | 672 | 0.990 | 1.000 | yes |
| 796 | 3 | 666 | 0.961 | 1.000 | yes |
| 797 | 3 | 598 | 0.918 | 1.000 | yes |
| 798 | 3 | 807 | 0.955 | 1.000 | yes |
| 799 | 3 | 654 | 0.956 | 1.000 | yes |
| 800 | 3 | 666 | 0.976 | 1.000 | yes |
| 801 | 3 | 706 | 0.958 | 0.982 | yes |
| 846/2 | 4 | 786 | 0.999 | 1.000 | no |
| 847/2 | 3 | 770 | 0.961 | 0.966 | yes |
| 848/2 | 3 | 1468 | 0.815 | 0.771 | no |
| 849/2 | 5 | 1424 | 0.897 | 0.871 | yes |
| 850/2 | 4 | 788 | 0.864 | 0.770 | yes |
| 851/2 | 3 | 744 | 0.558 | 0.754 | no |
| 856/2 | 3 | 694 | 0.775 | 1.000 | yes |
| 870/2 | 3 | 1069 | 0.824 | 0.799 | no |
