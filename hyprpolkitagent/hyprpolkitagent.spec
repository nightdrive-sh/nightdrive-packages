# Polkit authentication agent for Hyprland: the password dialog for privileged actions.
# Started with the graphical session (systemd user unit, enabled globally in the image).

# A snapshot of upstream's main after 0.2.0, for its fix that wraps a long message and action instead of cutting
# them off (hyprwm/hyprpolkitagent#85, Nightdrive #2522), and the window sizing it builds on (#72, #74). Back to a
# release (Source0 from its tag) once one has them: the weekly check names 0.2.1 as newer than this.
%global commit dbbd98ac15948da8619f62f9ab0f4bf0d39dd187
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global snapdate 20261119

Name:           hyprpolkitagent
Version:        0.2.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Polkit authentication agent for Hyprland

License:        BSD-3-Clause
URL:            https://github.com/hyprwm/hyprpolkitagent
Source0:        %{url}/archive/%{commit}/%{name}-%{shortcommit}.tar.gz
# The default config path, ~/.config/hyprpolkitagent/hyprpolkitagent.conf, read again without XDG_CONFIG_HOME: since
# -c/--config (upstream #80) the snapshot looked in ~/.config/.config and ran on its defaults (Nightdrive #2522)
Patch0:         hyprpolkitagent-config-home.patch

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(hyprgraphics)
BuildRequires:  pkgconfig(hyprlang)
BuildRequires:  pkgconfig(hyprtoolkit)
BuildRequires:  pkgconfig(hyprutils)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(sdbus-c++) >= 2

Requires:       polkit

%description
A polkit authentication agent for Hyprland, built on hyprtoolkit.

%prep
%autosetup -p1 -n %{name}-%{commit}

%build
%cmake
%cmake_build

%install
%cmake_install

%post
%systemd_user_post %{name}.service

%preun
%systemd_user_preun %{name}.service

%files
%license LICENSE
%{_libexecdir}/hyprpolkitagent
%{_userunitdir}/%{name}.service
%{_datadir}/dbus-1/services/org.hyprland.hyprpolkitagent.service

%changelog
* Mon Dec 07 2026 Jari Lehtinen <jari@feature.fi> - 0.2.0^20261119gitdbbd98a-1
- Snapshot of main: long messages and actions wrap (#85), the window sizes to window_width and the password
  field (#74), re-registers after polkitd restarts (#83), keeps a password typed before the prompt (#84)
- Patch: the default config path without XDG_CONFIG_HOME, broken since -c/--config (#80)

* Fri Oct 16 2026 Christoph Pracht - 0.2.0-1
- Initial package
