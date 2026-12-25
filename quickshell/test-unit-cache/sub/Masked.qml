import QtQuick
QtObject {
	property string v: "base"
//@ if false
	Component.onCompleted: v = "MASKED"
//@ endif
}
