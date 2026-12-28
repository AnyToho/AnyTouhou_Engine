export SECS=66
one "$NEW" sndmidi.exe none-midi1
for r in 1 2 3; do one "$OLD" sndnone.exe none-old$r; one "$NEW" sndnone.exe none-new44$r; one "$OLD" sndall.exe all-old$r; one "$DLL" sndall.exe all-dll$r; one "$NEW&audioFreq=11025" sndall.exe all-new11$r; one "$NEW&audioFreq=22050" sndall.exe all-new22$r; one "$NEW" sndall.exe all-new44$r; done
one "$OLD" sndzero.exe zero-old1; one "$NEW" sndzero.exe zero-new441; one "$OLD" sndmus.exe mus-old1; one "$NEW" sndmus.exe mus-new441
