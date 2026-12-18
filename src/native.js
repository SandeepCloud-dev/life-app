import { registerPlugin } from '@capacitor/core';
import { Filesystem } from '@capacitor/filesystem';
import { LocalNotifications } from '@capacitor/local-notifications';
import { Share } from '@capacitor/share';
import { App } from '@capacitor/app';
const Bars = registerPlugin('Bars');
window.NP = { Filesystem, LocalNotifications, Share, App, Bars };
