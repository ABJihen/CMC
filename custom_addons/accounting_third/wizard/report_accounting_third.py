# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
import time
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp 



class report_slipapproved(models.TransientModel):
    _name = 'report.slipapproved'
    _description = 'Slip Approved'
    
    date_from = fields.Date('From', default=time.strftime('%Y-01-01') )
    date_to = fields.Date('To',default= time.strftime('%Y-12-31'))
    approving = fields.Many2one('res.users', string='approving')
    
    @api.v7
    def check_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = {}
        data['ids'] = context.get('active_ids', [])
        data['model'] = context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read(cr, uid, ids, ['date_from','date_to','approving'], context=context)[0]
        used_context = self._build_contexts(cr, uid, ids, data, context=context)
        data['form']['used_context'] = dict(used_context, lang=context.get('lang', 'en_US'))
        return self._print_report(cr, uid, ids, data, context=context)
    
    @api.v7
    def _build_contexts(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        result = {}
        result['date_to'] = 'date_to' in data['form'] and data['form']['date_to'] or False
        result['date_from'] = 'date_from' in data['form'] and data['form']['date_from'] or False
        result['approving'] = 'approving' in data['form'] and data['form']['approving'] or False
        return result
    
    @api.v7
    def _print_report(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['date_from','date_to','approving'])[0])
        return self.pool['report'].get_action(cr, uid, [], 'accounting_third.report_slipapproved', data=data, context=context)   
      
      
      
class report_outstandingsupplier(models.TransientModel):
    _name = 'report.outstandingsupplier'
    _description = 'Outstanding supplier'

    date_from = fields.Date('From', default=time.strftime('%Y-01-01') )
    date_to = fields.Date('To',default= time.strftime('%Y-12-31'))

    @api.v7
    def check_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = {}
        data['ids'] = context.get('active_ids', [])
        data['model'] = context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read(cr, uid, ids, ['date_from','date_to'], context=context)[0]
        used_context = self._build_contexts(cr, uid, ids, data, context=context)
        data['form']['used_context'] = dict(used_context, lang=context.get('lang', 'en_US'))
        return self._print_report(cr, uid, ids, data, context=context)

    @api.v7
    def _build_contexts(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        result = {}
        result['date_to'] = 'date_to' in data['form'] and data['form']['date_to'] or False
        result['date_from'] = 'date_from' in data['form'] and data['form']['date_from'] or False
        return result

    @api.v7
    def _print_report(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['date_from','date_to'])[0])
        return self.pool['report'].get_action(cr, uid, [], 'accounting_third.report_outstandingsupplier', data=data, context=context)      

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: