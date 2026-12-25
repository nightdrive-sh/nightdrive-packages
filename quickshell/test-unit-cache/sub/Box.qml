import QtQuick
import "../lib.js" as Lib
Item { property int w: 1; signal poked(int amount); enum Kind { K = 7 } property int kind: Box.K; property string t: `x${Lib.twice(w)}` }
