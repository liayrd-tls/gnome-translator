/* extension.js
 *
 * GNOME Translator Extension
 * This is an EXAMPLE showing how to convert the Python app to a GNOME extension
 *
 * IMPORTANT: This requires complete rewrite in JavaScript (GJS)
 * The current Python application cannot be directly converted.
 */

import St from 'gi://St';
import GObject from 'gi://GObject';
import Clutter from 'gi://Clutter';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

// Translation Popup Widget
const TranslationPopup = GObject.registerClass(
class TranslationPopup extends St.BoxLayout {
    _init() {
        super._init({
            style_class: 'translation-popup',
            vertical: true,
            visible: false
        });

        // Original text label
        this._originalLabel = new St.Label({
            text: '',
            style_class: 'translation-original'
        });
        this.add_child(this._originalLabel);

        // Translated text label
        this._translatedLabel = new St.Label({
            text: '',
            style_class: 'translation-result'
        });
        this.add_child(this._translatedLabel);

        Main.layoutManager.addChrome(this);
    }

    show_translation(original, translated) {
        this._originalLabel.text = original;
        this._translatedLabel.text = translated;

        // Position near pointer
        let [x, y] = global.get_pointer();
        this.set_position(x + 20, y + 20);

        this.show();

        // Auto-hide after 10 seconds
        if (this._hideTimeout) {
            GLib.Source.remove(this._hideTimeout);
        }
        this._hideTimeout = GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT, 10, () => {
            this.hide();
            this._hideTimeout = null;
            return GLib.SOURCE_REMOVE;
        });
    }

    destroy() {
        if (this._hideTimeout) {
            GLib.Source.remove(this._hideTimeout);
        }
        super.destroy();
    }
});

// Main Extension Class
export default class TranslatorExtension extends Extension {
    enable() {
        console.log('GNOME Translator extension enabled');

        // Create popup
        this._popup = new TranslationPopup();

        // Register hotkey
        Main.wm.addKeybinding(
            'translate-selection',
            this.getSettings(),
            Meta.KeyBindingFlags.NONE,
            Shell.ActionMode.NORMAL,
            this._onTranslateHotkey.bind(this)
        );

        // Add indicator to top bar (optional)
        this._indicator = new PanelMenu.Button(0.0, 'Translator', false);
        let icon = new St.Icon({
            icon_name: 'preferences-desktop-locale-symbolic',
            style_class: 'system-status-icon'
        });
        this._indicator.add_child(icon);
        Main.panel.addToStatusArea('translator', this._indicator);
    }

    disable() {
        console.log('GNOME Translator extension disabled');

        // Remove hotkey
        Main.wm.removeKeybinding('translate-selection');

        // Destroy popup
        if (this._popup) {
            this._popup.destroy();
            this._popup = null;
        }

        // Remove indicator
        if (this._indicator) {
            this._indicator.destroy();
            this._indicator = null;
        }
    }

    _onTranslateHotkey() {
        // Get selected text from clipboard
        let clipboard = St.Clipboard.get_default();
        clipboard.get_text(St.ClipboardType.PRIMARY, (clipboard, text) => {
            if (text) {
                this._translateText(text);
            }
        });
    }

    async _translateText(text) {
        // This needs to be implemented:
        // 1. Call translation API (need to use GLib.spawn or Soup for HTTP)
        // 2. Parse response
        // 3. Show in popup

        try {
            // Example using subprocess to call Python script
            // OR implement HTTP request using libsoup

            // For now, just show a placeholder
            this._popup.show_translation(text, '[Translation would appear here]');

            // Real implementation would look like:
            // let translated = await this._callTranslationAPI(text);
            // this._popup.show_translation(text, translated);

        } catch (error) {
            console.error('Translation error:', error);
        }
    }
}
