# RU: Отключаем агрессивное --as-needed, чтобы не ломать линковку плагинов.
# EN: Disable aggressive --as-needed to avoid breaking plugin linkage.
%undefine _ld_as_needed

Name:           ebtables
Version:        2.0.11
Release:        1%{?dist}
License:        GPL-2.0-or-later
URL:            http://ebtables.sourceforge.net/
Source0:        https://ftp.netfilter.org/pub/ebtables/ebtables-%{version}.tar.gz
Source1:        ebtables-legacy-save
Source2:        ebtables-helper
Source3:        ebtables.service
Source4:        ebtables-config

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

Summary:        Ethernet bridge frame table administration tool
Summary(ru):    Утилиты администрирования таблиц фильтрации кадров Ethernet-мостов

BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  gcc
BuildRequires:  libtool
BuildRequires:  make
BuildRequires:  systemd

Requires(post):   %{_sbindir}/update-alternatives
Requires(postun): %{_sbindir}/update-alternatives

%description
Ebtables is a tool for managing Ethernet frame filtering tables in the Linux
kernel. It allows administrators to define rules for filtering, modifying and
redirecting Ethernet frames at the bridge level, similar in concept to iptables
but for Ethernet.

%description -l ru
Ebtables — инструмент для управления таблицами фильтрации Ethernet-кадров в ядре
Linux. Он позволяет настраивать правила фильтрации, изменения и перенаправления
кадров на уровне мостов, по аналогии с iptables, но для Ethernet.

%package legacy
Summary:        Legacy ebtables binaries and compatibility helpers
Summary(ru):    Устаревшие утилиты ebtables и скрипты совместимости
Requires(post):   %{_bindir}/readlink
Requires(post):   %{_sbindir}/update-alternatives
Requires(postun): %{_sbindir}/update-alternatives

%description -n %{name}-legacy
This subpackage provides the legacy ebtables binaries and helper scripts that
may be required by older systems or scripts.

%description -l ru -n %{name}-legacy
Подпакет содержит устаревшие версии утилит ebtables и вспомогательные скрипты,
которые могут требоваться старым программным обеспечением или скриптами.

%package services
Summary:        systemd service files for ebtables
Summary(ru):    Файлы systemd-сервиса для ebtables
Obsoletes:      ebtables-compat < 2.0.10-39

%description -n %{name}-services
This subpackage provides the systemd unit and helper files for managing ebtables
rules during system startup.

%description -l ru -n %{name}-services
Подпакет содержит unit-файл systemd и вспомогательные файлы для управления
правилами ebtables при запуске системы.

%prep
%autosetup -p1 -n ebtables-%{version}

# RU: Конвертируем файл в UTF-8 (нужен корректный вывод документации).
# EN: Convert file to UTF-8 (for correct documentation rendering).
f=THANKS; iconv -f iso-8859-1 -t utf-8 "$f" -o "$f.utf8"; mv -f "$f.utf8" "$f"

%build
./autogen.sh
%configure \
  --disable-silent-rules \
  LOCKFILE=/run/ebtables.lock
%make_build

%install
%make_install

install -D -m 0644 %{SOURCE3} %{buildroot}%{_unitdir}/ebtables.service
install -D -m 0755 %{SOURCE2} %{buildroot}%{_libexecdir}/ebtables-helper
install -D -m 0600 %{SOURCE4} %{buildroot}%{_sysconfdir}/sysconfig/ebtables-config
touch %{buildroot}%{_sysconfdir}/sysconfig/ebtables

# RU: Устанавливаем ebtables-legacy-save.
# EN: Install ebtables-legacy-save.
install -D -m 0755 %{SOURCE1} %{buildroot}%{_sbindir}/ebtables-legacy-save

# RU: Удаляем libtool archive.
# EN: Remove libtool archive.
rm -f %{buildroot}%{_libdir}/libebtc.la

# RU: Удаляем бинарники, которые не используем.
# EN: Remove binaries which are not used.
rm -f %{buildroot}%{_sbindir}/ebtables{d,u}

# RU: Готовим заглушки под alternatives.
# EN: Prepare placeholder stubs for alternatives.
touch %{buildroot}%{_sbindir}/ebtables
touch %{buildroot}%{_sbindir}/ebtables-save
touch %{buildroot}%{_sbindir}/ebtables-restore
touch %{buildroot}%{_mandir}/man8/ebtables.8

%post legacy
pfx=%{_sbindir}/ebtables
manpfx=%{_mandir}/man8/ebtables
for sfx in "" "-restore" "-save"; do
    if [ "$(readlink -e $pfx$sfx)" == $pfx$sfx ]; then
        rm -f $pfx$sfx
    fi
done
if [ "$(readlink -e $manpfx.8.gz)" == $manpfx.8.gz ]; then
    rm -f $manpfx.8.gz
fi
%{_sbindir}/update-alternatives --install \
    $pfx ebtables $pfx-legacy 10 \
    --slave $pfx-save ebtables-save $pfx-legacy-save \
    --slave $pfx-restore ebtables-restore $pfx-legacy-restore \
    --slave $manpfx.8.gz ebtables-man $manpfx-legacy.8.gz
 /sbin/ldconfig

%postun legacy
if [ $1 -eq 0 ]; then
    %{_sbindir}/update-alternatives --remove ebtables %{_sbindir}/ebtables-legacy
fi
 /sbin/ldconfig

# RU: При обновлении ebtables -> ebtables-{legacy,services} восстанавливаем alternatives.
# EN: When upgrading ebtables -> ebtables-{legacy,services}, restore alternatives.
%triggerpostun legacy -- ebtables
pfx=%{_sbindir}/ebtables
manpfx=%{_mandir}/man8/ebtables
%{_sbindir}/update-alternatives --install \
    $pfx ebtables $pfx-legacy 10 \
    --slave $pfx-save ebtables-save $pfx-legacy-save \
    --slave $pfx-restore ebtables-restore $pfx-legacy-restore \
    --slave $manpfx.8.gz ebtables-man $manpfx-legacy.8.gz

%post services
%systemd_post ebtables.service

%preun services
%systemd_preun ebtables.service

%postun services
%systemd_postun ebtables.service

%files
%license COPYING
%doc ChangeLog THANKS

%files -n %{name}-legacy
%license COPYING
%doc ChangeLog THANKS
%{_sbindir}/ebtables-legacy*
%{_sysconfdir}/ethertypes
%{_mandir}/*/ebtables-legacy*
%attr(0755,root,root) %{_libdir}/libebtc.so*
%ghost %{_sbindir}/ebtables
%ghost %{_sbindir}/ebtables-save
%ghost %{_sbindir}/ebtables-restore
%ghost %{_mandir}/man8/ebtables.8.gz

%files -n %{name}-services
%{_unitdir}/ebtables.service
%{_libexecdir}/ebtables-helper
%config(noreplace) %{_sysconfdir}/sysconfig/ebtables-config
%ghost %{_sysconfdir}/sysconfig/ebtables

%changelog
* Sat Jan 10 2026 NiceOS Team <niceos@ncsgp.ru> - 2.0.11-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
