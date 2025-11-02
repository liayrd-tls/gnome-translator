/* prefs.js
 *
 * Preferences for GNOME Translator Extension
 */

import Adw from 'gi://Adw';
import Gtk from 'gi://Gtk';
import {ExtensionPreferences} from 'resource:///org/gnome/Shell/Extensions/js/extensions/prefs.js';

export default class TranslatorPreferences extends ExtensionPreferences {
    fillPreferencesWindow(window) {
        // Create a preferences page
        const page = new Adw.PreferencesPage({
            title: 'General',
            icon_name: 'dialog-information-symbolic',
        });
        window.add(page);

        // Create a preferences group
        const group = new Adw.PreferencesGroup({
            title: 'Translation Settings',
            description: 'Configure translation behavior',
        });
        page.add(group);

        // Target Language row
        const langRow = new Adw.ComboRow({
            title: 'Target Language',
            subtitle: 'Language to translate to',
        });

        const langModel = new Gtk.StringList();
        langModel.append('English (en)');
        langModel.append('Russian (ru)');
        langModel.append('Spanish (es)');
        langModel.append('French (fr)');
        langModel.append('German (de)');
        // Add more languages...

        langRow.model = langModel;

        group.add(langRow);

        // Hotkey row (read-only, configured via settings)
        const hotkeyRow = new Adw.ActionRow({
            title: 'Hotkey',
            subtitle: 'Ctrl+Alt+T (configure in Keyboard Shortcuts)',
        });
        group.add(hotkeyRow);
    }
}
