# Quickshell, the toolkit Nightdrive's top bar, menus, launcher and apps are written in. Fedora 44 has 0.2.1^git20260209,
# whose Hyprland module crashes on Hyprland 0.57 (special workspaces have an address there, not an id: two of them with
# windows and HyprlandWorkspace::insertToplevel gets a null pointer). 0.3.2 reads the new format (upstream fae96f1).
# Based on Fedora's spec (src.fedoraproject.org/rpms/quickshell, by Neal Gompa); leaves the COPR once Fedora has 0.3.2.

# No crash handler: it needs cpptrace, which Fedora doesn't have and COPR's builds can't fetch (no network).
# Fedora's 0.2.1 had none either (breakpad off).
%bcond crash_handler 0
# Not available in RHEL
%bcond x11 %[%{undefined rhel}]

# The tag's commit, for `qs --version` (the archive has no .git to read it from)
%global commit 4f508be500dea6e5732cc3d50382a0048b17e7b1

Name:               quickshell
Version:            0.3.2
Release:            8%{?dist}
Summary:            Flexible QtQuick based desktop shell toolkit
# Code is LGPL, Hyprland protocols are BSD-3-Clause, wlr protocols are HPND-sell-variant
License:            LGPL-3.0-or-later and BSD-3-Clause and HPND-sell-variant
URL:                https://quickshell.org/
Source:             https://git.outfoxxed.me/%{name}/%{name}/archive/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

# Upstream 4befab5, after 0.3.2: a Hyprland workspace that changes its id keeps it in Quickshell (the same
# workspace-address work as fae96f1). Drop with the next release.
Patch:              quickshell-follow-workspace-id-changes.patch
# Ours: Quickshell.Wayland's PointerHold, the touchpad's hold gesture (pointer-gestures v3), which Qt's wayland client
# ignores. Nightdrive's apps stop a scroll's glide when the fingers land on the touchpad (Nightdrive #5645).
Patch:              quickshell-pointer-hold.patch
# Ours: the pragma EnableQtWebEngineQuick, for a WebEngineView in a config (Nightdrive's Maps, #5930). Loaded by name
# at run time, so qt6-qtwebengine is no dependency here.
Patch:              quickshell-webengine-pragma.patch
# Ours: a disk cache of the compiled QML, which Qt keeps only for file: urls and not for Quickshell's qs: ones, so every
# start compiled the whole config (Nightdrive #5941). After a Qt update run test-unit-cache/run.sh with the new build.
Patch:              quickshell-qml-unit-cache.patch
# Ours: the config is destroyed before the application, whose end closes the wayland connection. A `qs kill` while the
# reload popup showed crashed the shell on its way out (Nightdrive #5969, upstream's issue 950).
Patch:              quickshell-exit-order.patch
# Ours: the .desktop files are read again only when an applications folder changes, not at every file made in the home
# folder, and an app in two folders keeps its object (Nightdrive #6382).
Patch:              quickshell-desktop-entry-scan.patch

BuildRequires:      cmake
BuildRequires:      cmake(Qt6Core)
BuildRequires:      cmake(Qt6Qml)
BuildRequires:      cmake(Qt6CorePrivate)
BuildRequires:      cmake(Qt6QuickPrivate)
BuildRequires:      cmake(Qt6ShaderTools)
BuildRequires:      cmake(Qt6WaylandClient)
BuildRequires:      desktop-file-utils
BuildRequires:      gcc-c++
BuildRequires:      ninja-build
BuildRequires:      pkgconfig(CLI11)
BuildRequires:      pkgconfig(glib-2.0)
BuildRequires:      pkgconfig(gbm)
BuildRequires:      pkgconfig(jemalloc)
BuildRequires:      pkgconfig(libdrm)
BuildRequires:      pkgconfig(libpipewire-0.3)
BuildRequires:      pkgconfig(pam)
BuildRequires:      pkgconfig(polkit-agent-1)
BuildRequires:      pkgconfig(wayland-client)
BuildRequires:      pkgconfig(wayland-protocols)
BuildRequires:      spirv-tools
# New in 0.3: screencopy's Vulkan backend
BuildRequires:      vulkan-headers
%if %{with x11}
BuildRequires:      pkgconfig(xcb)
%endif
%if %{with crash_handler}
BuildRequires:      cpptrace-devel
%endif

# Quickshell uses Qt's private API, which may change in any Qt release: it runs only with the Qt it was built against.
# Fedora rebuilds its own with every Qt update; this one holds a Qt update back until the COPR rebuilds it, rather
# than crash the desktop after one (Fedora's packaging guidelines for private Qt API).
%{?_qt6:Requires:   %{_qt6}%{?_isa} = %{_qt6_version}}
# Add undetectable runtime dependencies
Requires:           qt6-qtsvg%{?_isa}

Provides:           desktop-notification-daemon = %{version}-%{release}
Provides:           PolicyKit-authentication-agent = %{version}-%{release}

%description
Quickshell is a toolkit for building status bars, widgets,
lockscreens, and other desktop components using QtQuick.

It can be used alongside a Wayland compositor to build
a complete desktop environment.

%prep
# The forge names the archive's folder after the commit since 25.12.2026
%autosetup -p1 -n %{name}-%(c=%{commit}; echo ${c:0:12})

%conf
%cmake  -GNinja \
        -DCMAKE_BUILD_TYPE=RelWithDebInfo \
        -DCMAKE_SKIP_INSTALL_RPATH=ON \
        -DDISTRIBUTOR="Nightdrive COPR" \
        -DINSTALL_QML_PREFIX=%{_lib}/qt6/qml \
        -DCRASH_HANDLER=%{?with_crash_handler:ON}%{!?with_crash_handler:OFF} \
        -DX11=%{?with_x11:ON}%{!?with_x11:OFF} \
        -DGIT_REVISION=%{commit} \
        %{nil}

%build
%cmake_build

%install
%cmake_install

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/*.desktop

%files
%license LICENSE*
%doc BUILD.md CONTRIBUTING.md README.md changelog/
%{_bindir}/qs
%{_bindir}/quickshell
%{_datadir}/applications/org.quickshell.desktop
%{_datadir}/icons/hicolor/scalable/apps/org.quickshell.svg
%{_qt6_qmldir}/Quickshell/

%changelog
* Thu Dec 31 2026 Jari Lehtinen <jari@feature.fi> - 0.3.2-8
- The .desktop files are read again only when an applications folder changes, not at every file made in the home folder

* Sun Dec 27 2026 Jari Lehtinen <jari@feature.fi> - 0.3.2-7
- The QML cache's patch builds with Qt 6.12 too (Fedora 45), whose QQmlPrivate::CachedQmlUnit has no unused2

* Sun Dec 27 2026 Jari Lehtinen <jari@feature.fi> - 0.3.2-6
- The config is destroyed before the application: a qs kill while the reload popup shows no longer crashes

* Fri Dec 25 2026 Jari Lehtinen <jari@feature.fi> - 0.3.2-5
- A disk cache of the compiled QML: a warm start no longer compiles the whole config

* Fri Dec 25 2026 Nightdrive - 0.3.2-4
- The pragma EnableQtWebEngineQuick: a config can show a WebEngineView (Nightdrive's Maps)

* Mon Dec 21 2026 Jari Lehtinen <jari@feature.fi> - 0.3.2-3
- PointerHold in Quickshell.Wayland: the touchpad's hold gesture, so a glide stops when the fingers land

* Tue Dec 15 2026 Jari Lehtinen <jari@feature.fi> - 0.3.2-2
- Rebuild for Qt 6.11.3

* Sat Nov 14 2026 Jari Lehtinen <jari@feature.fi> - 0.3.2-1
- 0.3.2 for Hyprland 0.57's workspace addresses, with upstream 4befab5
- No crash handler (cpptrace isn't in Fedora); vulkan-headers for screencopy
- Requires the Qt it was built against

* Mon Aug 31 2026 Jan Grulich <jgrulich@redhat.com> - 0.2.1^git20260209.dacfa9d-5
- Rebuild (qt6)

* Mon Feb 16 2026 Neal Gompa <ngompa@fedoraproject.org> - 0.2.1^git20260209.dacfa9d-1
- Bump to git snapshot

* Sun Jan 04 2026 Neal Gompa <ngompa@fedoraproject.org> - 0.2.1-7
- Initial package based on ErrorNoInternet/quickshell COPR version
