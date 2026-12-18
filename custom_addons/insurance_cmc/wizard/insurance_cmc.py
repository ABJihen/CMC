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

class invoice_insurance(models.TransientModel):
    _name = 'invoice.insurance'
    _description = 'Invoice Insurance'

    invoice_id = fields.Many2one('account.invoice', 'Invoice' )
    partner_id = fields.Many2one('res.partner', 'Partner', )
    insured = fields.Selection([('O','Insured'),('N','No Insured'),('S','Suspendu')],'Insured')
    from_date = fields.Date('From Date')
    to_date = fields.Date('To Date', default=fields.Date.context_today)
    resident = fields.Selection([('R','Resident'),('N','No Resident')],'Resident')
    state_invoice = fields.Selection([('Open','Open'),('Paid','Paid')],'State Invoice')

    
    @api.multi
    def action_open_window(self):
        """
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: the ID or list of IDs if we want more than one

            @return:
        """       
        context = self._context
        
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('invoice.insurance.tree', 'tree'))
        view_res = self._cr.fetchone()[0]
                
        domain=[('type','=','out_invoice')]
     
        if(self.from_date): 
            domain.append(('date','>=',self.from_date))
        if(self.to_date): 
            domain.append(('date','<=',self.to_date))    
        if(self.partner_id):    
            partner_name=self.env['res.partner'].browse(self.partner_id.id).name
            domain.append(('partner_id','=',partner_name)) 
        if(self.state_invoice):
            if(self.state_invoice=='Open'):    
                domain.append(('commercial_residual','>',0))
            else:
                domain.append(('commercial_residual','=',0))
                
        if(self.insured):
            if(self.insured=='O'):
                if(self.from_date):
                    domain.append(('date_insured','<=',self.from_date))
                    domain.append(('insured','ilike',self.insured))
                else:
                    domain.append(('insured','ilike',self.insured))
            elif(self.insured=='N'):
                domain.append(('insured','ilike',self.insured))        
            elif(self.insured=='S'):
                domain.append(('insured','ilike',self.insured))     
        
        if(self.resident):
            if(self.resident=='R'):    
                domain.append(('resident','ilike',self.resident))
            elif(self.resident=='N'):
                domain.append(('resident','ilike',self.resident))      
                
        
        return {
            'name': _('Invoice Insurance'),
            'context': context,
            'view_type': 'form',
            "view_mode": 'tree',
            'res_model':'commercial.balance',
            'type': 'ir.actions.act_window',
            'domain': domain,
            'views': [(view_res,'tree')],
            'view_id': False,
            'search_view_id': False
        }

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
