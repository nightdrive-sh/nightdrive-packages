//@ pragma UseQApplication
import QtQuick
import QtQml.Models
import Quickshell
import "sub"
import "lib.js" as Lib
import "plain.js" as Plain

ShellRoot {
	id: root
	signal ping(int x, string y)
	property int n: 0
	property alias inner: box.w
	function out(k, v) { console.warn("OUT " + k + "=" + v); }
	component Inline: QtObject { property int v: Lib.twice(21) }
	enum Mode { A, B = 5 }

	Box { id: box; w: 3; onPoked: root.out("implicit", amount + 1) }
	Inline { id: inl }
	ListModel { id: lm; ListElement { name: "a"; act: () => 7 } ListElement { name: "b" } }
	Item {
		id: it
		states: State { name: "s"; when: root.n > 0
			PropertyChanges { it.width: root.n * 10 }
			StateChangeScript { script: { let z = root.n; root.out("script", z + 1); } } }
	}
	Connections { target: root; function onPing(x, y) { root.out("conn", x + y); } }
	onPing: (x, y) => root.out("arrow", y + x)
	LazyLoader { id: lazy; source: "sub/Lazy.qml"; loading: true }
	Component { id: bad; Item { Component.onCompleted: { try { undefinedThing.x; } catch (e) { root.out("err", e.fileName + ":" + e.lineNumber); } } } }
	Handlers {}
	Relist {}
	Timer { interval: 5000; running: Quickshell.env("STAY"); onTriggered: root.out("late", Qt.createComponent("sub/Masked.qml?".slice(0, -1)).createObject(root).v) }
	Instantiator { model: lm; delegate: QtObject { required property string name; required property int index; Component.onCompleted: root.out("row" + index, name) } }
	Component.onCompleted: {
		out("lib", Lib.twice(4) + "," + Lib.count() + "," + Plain.up());
		out("inline", inl.v); out("enum", Shell2.val + "," + box.kind); out("alias", inner);
		out("le", lm.get(0).act()); out("single", Single.text); out("tr", qsTr("x"));
		out("resolved", Qt.resolvedUrl("sub/Box.qml") + " " + Qt.resolvedUrl("a.png"));
		n = 2; ping(1, "p"); box.poked(4); bad.createObject(root);
		out("width", it.width);
		out("dyn", Qt.createQmlObject("import QtQuick; QtObject { property int q: 9 }", root).q);
		out("lazy", Qt.createComponent("sub/Lazy.qml").createObject(root).hello); out("cmp", Qt.createComponent("sub/Lazy.qml").status);
		out("masked", Qt.createComponent("sub/Masked.qml").createObject(root).v);
		Qt.callLater(() => { out("stack", new Error().stack.split("\n")[0]); console.warn("END"); if (!Quickshell.env("STAY")) Qt.quit(); });
	}
}
