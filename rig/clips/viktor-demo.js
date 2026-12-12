// Effects for input/viktor-demo.mov (5 cut segments). Each effect starts 0.08 s before its word and ends at its cut.
const CUT = [0, 4.2917, 7.8917, 11.8417, 14.8417, 16.4583];
titleOrbit({ title: "3-PERSON TEAM", word: "three", until: CUT[1], size: 68, rx: 440, ry: 70 });
RIG.head = { x: 490, y: 205 };
tileScatter({ word: "launches,", until: CUT[2], head: { x: 640, y: 470 },
  spots: [[175, 215, -8], [520, 165, 6], [890, 205, -5], [150, 560, 10], [950, 590, -11], [130, 900, -4], [960, 950, 8]] });
spotlight({ word: "buried", until: CUT[3], lightTop: 150 });
glassRain({ word: "everything", until: CUT[4], spots: [
  [300, 180, 150], [560, 120, 130], [830, 200, 160], [430, 320, 120], [700, 290, 120], [250, 520, 140], [880, 470, 150], [330, 760, 130],
  [110, 330, 170, 1], [975, 300, 160, 1], [100, 1020, 190, 1], [975, 880, 170, 1], [120, 1480, 160, 1]] });
freezeFrame({ word: "nothing", until: CUT[5], stamp: "0:15", tagX: 610, tagY: 250 });
