# -*- coding: utf-8 -*-

from datetime import datetime
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp
# class transit_cmc(models.Model):
#     _name = 'transit_cmc.transit_cmc'

#     name = fields.Char()


class account_transit(models.TransientModel):

    _name = 'account.transit'

    date_from = fields.Date(string="Start Date")
    date_to = fields.Date(string="End Date")
    state_id = fields.Many2one("res.country.state", string='Region')
    resident = fields.Selection([('R', 'Resident'),('N', 'Non Resident')], string = 'Resident')
    invoice_id = fields.Many2one("account.invoice", string='Invoice')
    partner_id = fields.Many2one("res.partner", string='Client')

    @api.multi
    def print_comparative_report(self):
        #return self.env.ref('transit_cmc.action_comparative_report').report_action()
        data = {}
        data['form'] = self.read(['date_from', 'date_to', 'state_id', 'resident', 'invoice_id','partner_id'])[0]
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'transit_cmc.comparative_report_template',
            'datas': data,
        }
        
    @api.v7
    def check_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = {}
        data['ids'] = context.get('active_ids', [])
        data['model'] = context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read(cr, uid, ids, ['date_from',  'date_to', 'state_id','resident','invoice_id','partner_id'], context=context)[0]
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
        result['state_id'] = 'state_id' in data['form'] and data['form']['state_id'] or False
        result['resident'] = 'resident' in data['form'] and data['form']['resident'] or False
        result['invoice_id'] = 'invoice_id' in data['form'] and data['form']['invoice_id'] or False
        result['partner_id'] = 'partner_id' in data['form'] and data['form']['partner_id'] or False
        return result

    @api.v7
    def _print_report(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['date_from','date_to', 'state_id','resident','invoice_id','partner_id'])[0])
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'transit_cmc.report_factureglobaletransit',
            'datas': data,
        }

    @api.v7
    def check_report_partner(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = {}
        data['ids'] = context.get('active_ids', [])
        data['model'] = context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read(cr, uid, ids, ['date_from',  'date_to', 'state_id','resident','invoice_id','partner_id'], context=context)[0]
        used_context = self._build_contexts_partner(cr, uid, ids, data, context=context)
        data['form']['used_context'] = dict(used_context, lang=context.get('lang', 'en_US'))
        return self._print_report_partner(cr, uid, ids, data, context=context)

    @api.v7
    def _build_contexts_partner(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        result = {}
        result['date_from'] = 'date_from' in data['form'] and data['form']['date_from'] or False
        result['date_to'] = 'date_to' in data['form'] and data['form']['date_to'] or False
        result['state_id'] = 'state_id' in data['form'] and data['form']['state_id'] or False
        result['resident'] = 'resident' in data['form'] and data['form']['resident'] or False
        result['invoice_id'] = 'invoice_id' in data['form'] and data['form']['invoice_id'] or False
        result['partner_id'] = 'partner_id' in data['form'] and data['form']['partner_id'] or False
        return result

    @api.v7
    def _print_report_partner(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['date_from','date_to','state_id','resident','invoice_id','partner_id'])[0])
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'transit_cmc.report_factureglobalepartner',
            'datas': data,
        }

    def xls_export(self, cr, uid, ids, context=None):
        data = self.read(cr, uid, ids[0], context=context)
        datas = {
            'report_id': (data.get('report_id') and
                          data['report_id'][0] or None),
            'report_name': (data.get('report_id') and
                            data['report_id'][1] or None),
            'report_design': (data.get('report_xml_id') and
                              data['report_xml_id'][1] or None),
            'ids': context.get('active_ids', []),
            'model': 'account.invoice',
            'form': data,
        }

        return {
                    'type': 'ir.actions.report.xml',
                    'report_name': 'invoiceGlobalXLS',
                    'datas': datas,
                }
                
class code_ngp(models.Model):

    _inherit = ['mail.thread']
    _name = 'code.ngp'

    name = fields.Char(string="Name")
    categ_id = fields.Many2one("product.category", string='Product Category')
    code_ngp = fields.Char(related='categ_id.code_ngp', relation='product.category', string='Code NGP', readonly=True)


    