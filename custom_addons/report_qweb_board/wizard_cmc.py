
import time
from openerp import models, tools, fields, api, _

class suivi_etat(models.TransientModel):
    _name = 'suivi.etat'
    _description = 'Suivi Etat'
    
    date_from = fields.Datetime('Start Date')
    date_to = fields.Datetime('End Date')
    
    @api.v7
    def check_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = {}
        data['ids'] = context.get('active_ids', [])
        data['model'] = context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read(cr, uid, ids, ['date_from', 'date_to'], context=context)[0]
        used_context = self._build_contexts(cr, uid, ids, data, context=context)
        data['form']['used_context'] = dict(used_context, lang=context.get('lang', 'en_US'))
        return self._print_report(cr, uid, ids, data, context=context)
    
    @api.v7
    def _build_contexts(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        result = {}
        result['date_from'] = 'date_from' in data['form'] and data['form']['date_from'] or False
        result['date_to'] = 'date_to' in data['form'] and data['form']['date_to'] or False
        return result
    
    @api.v7
    def _print_report(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['date_from', 'date_to'])[0])
        return self.pool['report'].get_action(cr, uid, [], 'report_qweb_board.report_suivietat', data=data, context=context)
