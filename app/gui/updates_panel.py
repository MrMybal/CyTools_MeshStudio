"""The Updates page: the three streams, and what can be done with each.

The application is a GitHub release of the ``app`` folder: check, stage, verify, activate at the
next start, roll back. The engines are rebuilt from the revisions pinned in ``app/engines.json``
by the Installation page, and the weights follow their own catalogue, so those two streams are
reported here but acted on there. No button in this panel touches ``data/``.

Everything goes through the same operations as the CLI and MCP: ``update_status``,
``check_update``, ``stage_update``, ``activate_update`` and ``rollback_update``.
"""
from imgui_bundle import imgui

import cyui
from gui import widgets


class UpdatesPanel:
    def __init__(self, app):
        self.app = app
        self.status = {}
        self.check = {}
        self.loaded = False
        self.error = ''
        self.message = ''
        self.repository = ''
        self.source = ''
        self.sha256 = ''
        self.auto_check = False

    # ------------------------------------------------------------------ state
    def refresh(self):
        try:
            self.status = self.app.jobs.run_sync('update_status', {}, timeout=30)
            application = self.status.get('application') or {}
            self.repository = application.get('repository', '')
            self.auto_check = bool(application.get('checkAutomatically'))
            self.error = ''
        except Exception as exc:  # noqa: BLE001
            self.error = str(exc)
        self.loaded = True

    def _submit(self, operation, parameters, label):
        def done(job):
            self.refresh()
            outputs = job.get('outputs') or {}
            if operation == 'check_update':
                self.check = outputs
            if outputs.get('restartRequired'):
                self.message = self.app.tr('Recorded. Close and reopen the application to apply it.')
        self.app.jobs.submit(operation, parameters, callback=done, label=label)

    # ------------------------------------------------------------------- draw
    def draw(self):
        if not self.loaded:
            self.refresh()
        tr = self.app.tr
        cyui.panel_header(tr('Updates'), tr(
            'The application, the engines and the model weights are three separate streams. '
            'They have their own versions and their own licences, and an update never replaces '
            'the data folder.'))
        imgui.same_line()
        cyui.align_right(cyui.button_width(widgets.action('Refresh', cyui.icon.refresh, tr)))
        if cyui.button(widgets.action('Refresh', cyui.icon.refresh, tr), 'ghost'):
            self.refresh()
        if self.error:
            cyui.callout('error', self.error)
        if self.message:
            cyui.callout('success', self.message)
        cyui.space(6.0)

        self._draw_application()
        cyui.space(8.0)
        self._draw_engines()
        cyui.space(8.0)
        self._draw_models()

    # ------------------------------------------------------------ application
    def _draw_application(self):
        from cyinstaller_bridge import draw
        draw()

    def _draw_staged(self, busy):
        tr = self.app.tr
        staged = self.status.get('staged') or []
        if not staged:
            return
        cyui.space(4.0)
        cyui.section_title(tr('Staged, waiting for your decision'))
        for entry in staged:
            imgui.push_id('staged-' + entry['path'])
            imgui.align_text_to_frame_padding()
            imgui.text_unformatted(f"{entry.get('version', '?')}")
            imgui.same_line()
            cyui.text_dim(f"{entry.get('files', 0)} {tr('files')}, {tr('staged on')} {entry.get('stagedAt', '')}")
            cyui.tooltip(f"{entry['path']}\nSHA-256 {entry.get('sha256', '')}")
            imgui.same_line()
            imgui.begin_disabled(busy)
            if cyui.primary_button(tr('Activate at next start')):
                self._submit('activate_update', {'staged': entry['path']}, 'activate_update')
            imgui.end_disabled()
            imgui.pop_id()

    def _draw_pending(self, busy):
        tr = self.app.tr
        pending = self.status.get('pending')
        if not pending:
            return
        cyui.space(4.0)
        cyui.callout('warning', f"{tr('Waiting for a restart')}: {pending.get('mode', '')} "
                                f"{pending.get('fromVersion', '')} -> {pending.get('version', '')}")
        imgui.begin_disabled(busy)
        if cyui.button(tr('Cancel this change'), 'ghost'):
            self._submit('rollback_update', {'cancel': True}, 'cancel pending update')
        imgui.end_disabled()

    def _draw_backups(self, busy):
        tr = self.app.tr
        backups = self.status.get('backups') or []
        applied = self.status.get('lastApplied')
        if applied:
            cyui.space(4.0)
            cyui.text_faint(f"{tr('Last applied')}: {applied.get('fromVersion', '')} -> "
                            f"{applied.get('newVersion', '')} ({applied.get('appliedAt', '')})")
        if not backups:
            return
        cyui.space(4.0)
        cyui.section_title(tr('Backups kept'))
        for entry in backups:
            imgui.push_id('backup-' + entry['path'])
            imgui.align_text_to_frame_padding()
            imgui.text_unformatted(f"{entry.get('version', '?')}")
            imgui.same_line()
            cyui.text_dim(entry.get('savedAt', ''))
            cyui.tooltip(entry['path'])
            imgui.same_line()
            imgui.begin_disabled(busy)
            if cyui.button(tr('Restore this one at next start'), 'ghost', small=True):
                self._submit('rollback_update', {'backup': entry['path']}, 'rollback_update')
            imgui.end_disabled()
            imgui.pop_id()

    # ---------------------------------------------------------------- engines
    def _draw_engines(self):
        tr = self.app.tr
        engines = self.status.get('engines') or []
        installed = sum(1 for entry in engines if entry.get('installed'))
        if cyui.begin_card('##engine-stream'):
            cyui.heading(tr('Engines'), 3)
            imgui.same_line()
            cyui.badge(f"{installed}/{len(engines)} {tr('installed')}".upper())
            imgui.push_text_wrap_pos(0.0)
            cyui.text_dim(tr(
                'Each engine pins the upstream revision it was built against, in app/engines.json. '
                'Reinstalling an engine from the Installation tab checks out that exact revision.'))
            imgui.pop_text_wrap_pos()
            cyui.space(2.0)
            for entry in engines:
                cyui.status_dot(cyui.palette().success if entry.get('installed') else cyui.palette().textFaint)
                imgui.same_line(0.0, cyui.dp(4.0))
                imgui.text_unformatted(entry.get('engine', ''))
                sources = entry.get('sources') or {}
                if sources:
                    cyui.tooltip('\n'.join(f'{key}: {value}' for key, value in sources.items()))
            cyui.space(2.0)
            if cyui.button(widgets.action('Open the Installation tab', cyui.icon.download, tr), 'ghost'):
                self.app.select_tab('Installation')
        cyui.end_card()

    # ----------------------------------------------------------------- models
    def _draw_models(self):
        tr = self.app.tr
        models = self.status.get('models') or []
        installed = sum(1 for item in models if item.get('installed'))
        if cyui.begin_card('##model-stream'):
            cyui.heading(tr('Model weights'), 3)
            imgui.same_line()
            cyui.badge(f"{installed}/{len(models)} {tr('installed')}".upper())
            imgui.push_text_wrap_pos(0.0)
            cyui.text_dim(tr(
                'Weights follow their own catalogue (app/models/catalog.json) with their revision and '
                'their licence; see the Installation tab.'))
            imgui.pop_text_wrap_pos()
            pending = [item for item in models if not item.get('installed') and item.get('installable')]
            for item in pending:
                cyui.status_dot(cyui.palette().info)
                imgui.same_line(0.0, cyui.dp(4.0))
                imgui.text_unformatted(f"{item['id']}: {tr('can be installed')}")
        cyui.end_card()

    # ---------------------------------------------------------------- dialogs
    def accept_dialog(self, purpose, result):
        if str(purpose) != 'update-archive':
            return False
        path = result[0] if isinstance(result, (list, tuple)) else result
        if path:
            self.source = str(path)
        return True
