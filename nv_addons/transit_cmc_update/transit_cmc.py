# -*- coding: utf-8 -*-

from datetime import datetime
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp
import time
# class transit_cmc(models.Model):
#     _name = 'transit_cmc.transit_cmc'

#     name = fields.Char()


class account_transit(models.TransientModel):

    _inherit = 'account.transit'

    
    date_from = fields.Date(string="Start Date", default=time.strftime('%Y-01-01'))
    date_to = fields.Date(string="End Date", default= time.strftime('%Y-12-31'))   
    view_cl_only = fields.Boolean(string='View Only Classes')
    view_invoices = fields.Boolean(string='View Invoices', default=True)

    @api.multi
    def print_comparative_report(self):
        #return self.env.ref('transit_cmc.action_comparative_report').report_action()
        data = {}
        data['form'] = self.read(['date_from', 'date_to', 'state_id', 'resident', 'invoice_id','partner_id','view_cl_only','view_invoices'])[0]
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
        data['form'] = self.read(cr, uid, ids, ['date_from',  'date_to', 'state_id','resident','invoice_id','partner_id','view_cl_only','view_invoices'], context=context)[0]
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
        result['view_cl_only'] = 'view_cl_only' in data['form'] and data['form']['view_cl_only'] or False
        result['view_invoices'] = 'view_invoices' in data['form'] and data['form']['view_invoices'] or False
        return result

    @api.v7
    def _print_report(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['date_from','date_to', 'state_id','resident','invoice_id','partner_id','view_cl_only','view_invoices'])[0])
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
        data['form'] = self.read(cr, uid, ids, ['date_from',  'date_to', 'state_id','resident','invoice_id','partner_id','view_cl_only','view_invoices'], context=context)[0]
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
        result['view_cl_only'] = 'view_cl_only' in data['form'] and data['form']['view_cl_only'] or False
        result['view_invoices'] = 'view_invoices' in data['form'] and data['form']['view_invoices'] or False
        return result

    @api.v7
    def _print_report_partner(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['date_from','date_to','state_id','resident','invoice_id','partner_id','view_cl_only','view_invoices'])[0])
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'transit_cmc.report_factureglobalepartner',
            'datas': data,
        }

    '''def xls_export(self, cr, uid, ids, context=None):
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
                '''


class mrp_bom(models.Model):
    _inherit = 'mrp.bom'
    
    is_lot = fields.Boolean('Is Lot')
    
class report_product_bom(models.Model):
    _name = "report.product.bom"
    _description = "Report Stock tracking"
    _auto = False
    
    product_id = fields.Many2one('product.product', 'Product', readonly=True)
    qty = fields.Float(string='Quantity', )
    
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_product_bom')
        cr.execute("""
                    CREATE OR REPLACE view report_product_bom AS (
                        SELECT s.id AS product_id,
                            SUM(CASE WHEN s.ngp=s.composant_ngp THEN s.product_qty ELSE 0 END) AS qty
                        FROM(SELECT pp.id, pt.code_ngp AS ngp,  pt1.code_ngp AS composant_ngp, mbl.product_qty
                            FROM mrp_bom mb 
                            LEFT JOIN product_template pt ON pt.id=mb.product_tmpl_id
                            LEFT JOIN product_product pp ON pt.id=pp.product_tmpl_id
                            LEFT JOIN mrp_bom_line mbl ON mbl.bom_id=mb.id
                            LEFT JOIN product_product pp1 ON pp1.id=mbl.product_id
                            LEFT JOIN product_template pt1 ON pt1.id=pp1.product_tmpl_id
                            WHERE pt.active=True
                            AND mb.is_lot=True) s
                        GROUP BY s.id
                                
                       )
                """)
    

'''class stock_move(models.Model):
    _inherit = "stock.move"
    _name = "stock.move"

    product_weight = fields.Float('product_weight',related='product_id.classe', default=0.0,  digits=dp.get_precision('Product Unit of Measure'),)
    '''  