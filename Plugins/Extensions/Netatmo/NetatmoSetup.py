#!/usr/bin/python
# -*- coding: utf-8 -*- 
#  Netatmo for Dreambox-Enigma2
#
#  Coded by cmikula (c)2013
#  Support: www.i-have-a-dreambox.com
#  Python 3 port / modified by Benni16v aka 16v aka Benni aka Klaus_Guenther (www.das-konsolenmuseum.de)
#
#  This plugin is licensed under the Creative Commons 
#  Attribution-NonCommercial-ShareAlike 3.0 Unported 
#  License. To view a copy of this license, visit
#  http://creativecommons.org/licenses/by-nc-sa/3.0/ or send a letter to Creative
#  Commons, 559 Nathan Abbott Way, Stanford, California 94305, USA.
#
#  Alternatively, this plugin may be distributed and executed on hardware which
#  is licensed by Dream Multimedia GmbH.
#
#  This plugin is NOT free software. It is open source, you are allowed to
#  modify it (if you keep the license), but it may not be commercially 
#  distributed other than under the conditions noted above.
#
from .__init__ import _
from Screens.Screen import Screen
from Components.Sources.StaticText import StaticText
from Components.ActionMap import ActionMap
from Components.config import config, getConfigListEntry, ConfigYesNo, ConfigInteger, ConfigNothing
from Components.ConfigList import ConfigListScreen
from .compat import to_native_str

class NetatmoSetup(ConfigListScreen, Screen):
    def __init__(self, session):
        Screen.__init__(self, session)
        self.skinName = "NetatmoSetup_V5"
        self["setupActions"] = ActionMap(["ColorActions", "OkCancelActions", "MenuActions"],
        {
            "ok": self.keySave,
            "cancel": self.close,
            "red": self.close,
            "green": self.keySave,
            "blue": self.keyLogin,
        }, -2)
        self["key_red"] = StaticText(_("Close"))
        self["key_green"] = StaticText(_("Save"))
        self["key_blue"] = StaticText(_("Info"))
        self.list = []
        ConfigListScreen.__init__(self, self.list, session=self.session)
        self.initializeNetatmoConfig()
        self.createSetup()
        self.onShown.append(self.setWindowTitle)

    def setWindowTitle(self):
        from .Version import __version__, __revision__
        self.setTitle(_("Netatmo setup") + str.format(" {0}.{1}", __version__, __revision__) + " - Benni16v")
    
    def initializeNetatmoConfig(self):
        from .Netatmo import netatmo
        self.nl = {}
        for station in netatmo.stations:
            if station.measure:
                name = station.name
                d = {}
                d['module'] = {}
                d['Station'] = {'enabled':ConfigYesNo(False), 'name':name }
                d['Temperature_U'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(24, (1, 50)) }
                d['Temperature_L'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(0, (-30, 20)) }
                d['Humidity'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(50, (0, 100)) }
                d['Pressure'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(1100, (1, 1500)) }
                d['Noise'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(80, (1, 200)) }
                d['Co2'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(1500, (1, 2500)) }
                self.nl[name] = d
                for module in station.modules:
                    d = {}
                    if module.measure.has_temperature:
                        d['Temperature_U'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(24, (1, 50)) }
                        d['Temperature_L'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(0, (-30, 20)) }
                    if module.measure.has_humidity:
                        d['Humidity'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(50, (0, 100)) }
                    if module.measure.has_rainfall:
                        d['Rainfall1'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(10, (1, 10000)) }
                        d['Rainfall24'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(10, (1, 10000)) }
                    d['Battery'] = {'enabled':ConfigYesNo(False), 'limit':ConfigInteger(4500, (1500, 7000)) }
                    self.nl[name]['module'][module.module_name] = d
        
        try:
            conf = eval(config.Netatmo.notifications.value)
            if not isinstance(conf, dict):
                return;
            self.evalConfig(conf, self.nl)
        except:
            pass        
    
    def evalConfig(self, conf, d):
        for x in d:
            if x in conf:
                for y in conf[x]:
                    if y == 'module':
                        self.evalConfig(conf[x][y], d[x][y])
                        continue
                    if not 'limit' in conf[x][y]:
                        continue
                    d[x][y]['enabled'].value = True
                    d[x][y]['limit'].value = int(conf[x][y]['limit'])

    def getConfig(self, nl):
        di = {}
        for x in nl:
            if 'module' in nl[x]:
                m = self.getConfig(nl[x]['module'])
                if len(m) > 0:
                    di[x] = {}
                    di[x]['module'] = self.getConfig(nl[x]['module'])
            for y in nl[x]:
                if 'limit' in nl[x][y] and 'enabled' in nl[x][y] and nl[x][y]['enabled'].value:
                    if not x in di:
                        di[x] = {}
                    di[x][y] = {'limit': str(nl[x][y]['limit'].value) }
        return di
    
    def keySave(self):
        d = self.getConfig(self.nl)
        config.Netatmo.notifications.value = str(d)
        config.Netatmo.notifications.save()
        ConfigListScreen.keySave(self)

    def keyLogin(self):
        from Screens.MessageBox import MessageBox
        from .__init__ import PLUGIN_PATH
        self.session.open(MessageBox,
            _("The login with username and password is no longer supported by Netatmo.") + "\n" +
            _("Please create your own client_id, client_secret and refresh_token at dev.netatmo.com") + "\n" +
            _("and place them (refresh_token / client_id / client_secret, one per line) in the file:") + "\n" +
            PLUGIN_PATH + "netatmo.txt" + "\n\n" +
            "Python 3 port: Benni16v (www.das-konsolenmuseum.de)",
            type=MessageBox.TYPE_INFO)

    def keyLeft(self):
        ConfigListScreen.keyLeft(self)
        self.checkListentrys()

    def keyRight(self):
        ConfigListScreen.keyRight(self)
        self.checkListentrys()
        
    def checkListentrys(self):
        self.createSetup()
            
    def createSetup(self):
        self.list = []
        self.list.append(getConfigListEntry(_("Enable:"), config.Netatmo.enabled))
        self.list.append(getConfigListEntry(_("Get favorites:"), config.Netatmo.get_favorites))
        self.list.append(getConfigListEntry(_("Open last selected station/module:"), config.Netatmo.select_last))
        self.list.append(getConfigListEntry(_("Show with info bar:"), config.Netatmo.show_netatmobar))
        self.list.append(getConfigListEntry(_("Show with movie player:"), config.Netatmo.show_moviebar))
        self.list.append(getConfigListEntry(_("Show station list:"), config.Netatmo.show_stationlist))
        self.list.append(getConfigListEntry(_("Power source:"), config.Netatmo.powersource))
        if config.Netatmo.powersource.value == 'accu':
            self.list.append(getConfigListEntry(_("Correction factor (%):"), config.Netatmo.accu_correction_factor))
        #self.list.append(getConfigListEntry(_("Number format:"), config.Netatmo.number_format))
        self.list.append(getConfigListEntry(_("Update interval (minutes):"), config.Netatmo.update_interval))
        self.list.append(getConfigListEntry(_("Show info notification(s):"), config.Netatmo.show_notification))
        if config.Netatmo.show_notification.value:
            from .Netatmo import netatmo
            from .NetatmoCore import NetatmoUnit
            unit_temp = netatmo.getUint(NetatmoUnit.TEMPERATURE).strip()
            unit_pressure = netatmo.getUint(NetatmoUnit.PRESSURE).strip()
            self.list.append(getConfigListEntry(_("Notification time (in seconds):"), config.Netatmo.notifictaion_time))
            for x in self.nl:
                d = self.nl[x]
                self.list.append(getConfigListEntry(_("Station limits:") + " " + to_native_str(x), d['Station']['enabled']))
                if not d['Station']['enabled'].value:
                    continue
                self.list.append(getConfigListEntry(_("Temperature notification upper limit:") + " " + to_native_str(x), d['Temperature_U']['enabled']))
                if self.list[-1][1].value:
                    self.list.append(getConfigListEntry(_("Temperature upper limit (%s):") % unit_temp, d['Temperature_U']['limit']))
                self.list.append(getConfigListEntry(_("Temperature notification lower limit:") + " " + to_native_str(x), d['Temperature_L']['enabled']))
                if self.list[-1][1].value:
                    self.list.append(getConfigListEntry(_("Temperature lower limit (%s):") % unit_temp, d['Temperature_L']['limit']))

                self.list.append(getConfigListEntry(_("Humidity notification:") + " " + to_native_str(x), d['Humidity']['enabled']))
                if self.list[-1][1].value:
                    self.list.append(getConfigListEntry(_("Humidity limit (%):"), d['Humidity']['limit']))
                
                self.list.append(getConfigListEntry(_("Pressure notification:") + " " + to_native_str(x), d['Pressure']['enabled']))
                if self.list[-1][1].value:
                    self.list.append(getConfigListEntry(_("Pressure limit (%s):") % unit_pressure, d['Pressure']['limit']))
                
                self.list.append(getConfigListEntry(_("Noise notification:") + " " + to_native_str(x), d['Noise']['enabled']))
                if self.list[-1][1].value:
                    self.list.append(getConfigListEntry(_("Noise limit (dB):"), d['Noise']['limit']))
                
                self.list.append(getConfigListEntry(_("Co2 notification:") + " " + to_native_str(x), d['Co2']['enabled']))
                if self.list[-1][1].value:
                    self.list.append(getConfigListEntry(_("Co2 limit (ppm):"), d['Co2']['limit']))
                
                for xx in d['module']:
                    dd = d['module'][xx]
                    if 'Temperature_U' in dd:
                        self.list.append(getConfigListEntry(_("Temperature notification upper limit:") + " " + to_native_str(xx), dd['Temperature_U']['enabled']))
                        if self.list[-1][1].value:
                            self.list.append(getConfigListEntry(_("Temperature upper limit (%s):") % unit_temp, dd['Temperature_U']['limit']))
                    if 'Temperature_L' in dd:
                        self.list.append(getConfigListEntry(_("Temperature notification lower limit:") + " " + to_native_str(xx), dd['Temperature_L']['enabled']))
                        if self.list[-1][1].value:
                            self.list.append(getConfigListEntry(_("Temperature lower limit (%s):") % unit_temp, dd['Temperature_L']['limit']))
                    if 'Humidity' in dd:
                        self.list.append(getConfigListEntry(_("Humidity notification:") + " " + to_native_str(xx), dd['Humidity']['enabled']))
                        if self.list[-1][1].value:
                            self.list.append(getConfigListEntry(_("Humidity limit (%):"), dd['Humidity']['limit']))
                    if 'Rainfall1' in dd:
                        self.list.append(getConfigListEntry(_("Rainfall notification (hour):") + " " + to_native_str(xx), dd['Rainfall1']['enabled']))
                        if self.list[-1][1].value:
                            self.list.append(getConfigListEntry(_("Rainfall limit (mm/hour):"), dd['Rainfall1']['limit']))
                    if 'Rainfall24' in dd:
                        self.list.append(getConfigListEntry(_("Rainfall notification (day):") + " " + to_native_str(xx), dd['Rainfall24']['enabled']))
                        if self.list[-1][1].value:
                            self.list.append(getConfigListEntry(_("Rainfall limit (mm/day):"), dd['Rainfall24']['limit']))

                    self.list.append(getConfigListEntry(_("Battery notification:") + " " + to_native_str(xx), dd['Battery']['enabled']))
                    if self.list[-1][1].value:
                        self.list.append(getConfigListEntry(_("Battery limit (millivolt):"), dd['Battery']['limit']))

                self.list.append(getConfigListEntry("-"*40, ConfigNothing()))
                
                
        self["config"].setList(self.list)
