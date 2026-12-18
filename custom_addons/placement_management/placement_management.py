# -*- coding: utf-8 -*-
"""Classes and definitions for accounting_third."""
##############################################################################
#
#  Copyright (C) 2015 Therp BV <http://therp.nl>.
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU Affero General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU Affero General Public License for more details.
#
#  You should have received a copy of the GNU Affero General Public License
#  along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################


# -*- coding: utf-8 -*-
from openerp import models, tools, fields, api, _
from openerp.osv import osv
from openerp.tools.translate import _
from openerp.exceptions import except_orm, Warning, RedirectWarning
import openerp.addons.decimal_precision as dp
import time
from datetime import datetime
from datetime import timedelta
from math import *
from dateutil.relativedelta import relativedelta


class made_available(models.Model):

    _name = 'made.available'
    _inherit = ['mail.thread']
    
    num = fields.Char('Number')
    date_sent = fields.Date('Sent Date',required=True)
    date_value = fields.Date('Value Date',required=True)
    bank_name = fields.Many2one('res.partner.bank',string='bank')
    acc_number = fields.Char(related='bank_name.acc_number', string='Num Bank')
    partner_id = fields.Many2one('res.partner',string='Partner')
    amount = fields.Float(string='Amount',digits=dp.get_precision('Account'))
    state = fields.Selection([('draft', 'Draft'), ('validate', 'Validate'),('cancel', 'Cancel'),], string='Status', readonly=True, select=True, default='draft')

    @api.model 
    def create(self, vals): 
        vals['num'] = self.env['ir.sequence'].get('available.seq') 
        return super(made_available, self).create(vals)
      
    @api.multi 
    def action_validate(self):
        """ Changes placement to validate.
        @return: True
        """ 
        self.write({'state': 'validate'})
        return True  

    @api.multi 
    def action_cancel(self):
        """ Changes placement to cancel.
        @return: True
        """ 
        self.write({'state': 'cancel'})
        return True
        
class placement_type(models.Model):

    _name = 'placement.type'
    _inherit = ['mail.thread']
    
    type_placement = fields.Char('Type',required=True)
    
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []
        def _name_get(d):
            type_placement = d.get('type_placement','')
            if type_placement:
                name = '%s' % (type_placement)
            return (d['id'], name)

        result = []
        for l in self.browse(cr, user, ids, context=context):
            mydict = {
		'id': l.id,
		'type_placement': l.type_placement,
		}
	    result.append(_name_get(mydict))
        return result
    
class tmm_code(models.Model):

    _name = 'tmm.code'
    _inherit = ['mail.thread']
    
    code = fields.Char('Code',required=True)  
    
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []
        def _name_get(d):
            code = d.get('code','')
            if code:
                name = '%s' % (code)
            return (d['id'], name)

        result = []
        for l in self.browse(cr, user, ids, context=context):
            mydict = {
		'id': l.id,
		'code': l.code,
		}
	    result.append(_name_get(mydict))
        return result
    


class placement(models.Model):

    _name = 'placement'
    _inherit = ['mail.thread']
    
    
    @api.one 
    def _get_amount(self):
        
        nbr_action=self.nbr_action
        val_action=self.val_action     
        self.amount = nbr_action * val_action
        
    @api.one 
    def _get_rate_month(self):
        
        if self.rate_additionnal:
            rate= self.rate+self.rate_additionnal	  
        else:
            rate= self.rate
        rate_a = rate/100
        a=1./12
        rate_b=rate_a+1
        rate_c=rate_b**a
        rate_month =(rate_c -1)*100
        self.rate_month= rate_month     
    
    @api.one 
    def _get_fall(self):
        day=self.day
        if day<=30:
	    nb_month = 1
	    fall= (self.amount*(self.rate_month))/100
	else:
	    nb_month= day/30
            fall_month = (self.amount*(self.rate_month))/100
            fall= fall_month*nb_month
        self.fall = fall
        
    
        
    @api.one 
    def _get_theoretical_interet_brut(self):
       
        rate_month = self.rate_month
        self.theoretical_interet_brut  = (self.amount*(rate_month))/100
    
    @api.one 
    def _get_theoretical_interet_net(self):
       
        rate_month = self.rate_month
        self.theoretical_interet_net  = ((self.amount*(rate_month))/100)*(0.08)
        
    @api.one 
    def _get_date_end(self):
        
        date_end = datetime.now()+ relativedelta(days=self.day)
        self.date_end= date_end
        
    reference = fields.Char('Reference')    
    state = fields.Selection([('draft', 'Draft'), ('validate', 'Validate'),('cancel', 'Cancel'),], string='Status', readonly=True, select=True, default='draft')
    date = fields.Datetime('Date',required=True)
    date_end = fields.Datetime(compute='_get_date_end',string='Date end')
    day = fields.Integer('Day',required='True')
    code_tmm = fields.Many2one('tmm.code',string='code tmm')
    rate = fields.Float('Rate',required=True)
    rate_additionnal = fields.Float('Rate additional')
    type_placement = fields.Many2one('placement.type',required=True)
    num_doc = fields.Char('doc')
    nbr_action = fields.Float('nbr actions',required=True)
    val_action = fields.Float('val actions',required=True)
    amount = fields.Float(compute='_get_amount', string='amount_placement',digits=dp.get_precision('Account'))
    bank = fields.Many2one('res.partner.bank',required=True)
    partner_id =  fields.Many2one('res.partner', String="Partner")
    journal_id= fields.Many2one('account.journal', related='bank.journal_id', store=False,String="Journal")
    currency_id= fields.Many2one('res.currency', related='journal_id.currency',readonly=True, store=False,String="Currency",track_visibility='onchange')
    fall = fields.Float(compute='_get_fall', string='Fall')
    rate_month = fields.Float(compute='_get_rate_month', string='Fall',digits=dp.get_precision('Account'))
    theoretical_interet_brut = fields.Float(compute='_get_theoretical_interet_brut',string='Interet theoretical brut', digits=dp.get_precision('Account'))
    theoretical_interet_net = fields.Float(compute='_get_theoretical_interet_net',string='Interet theoretical net', digits=dp.get_precision('Account'))
    received_interet_brut = fields.Float(string='Interet received brut', digits=dp.get_precision('Account'))
    received_interet_net = fields.Float(string='Interet received net', digits=dp.get_precision('Account'))
    received_rate = fields.Float(string='rate received', digits=dp.get_precision('Account'))
    ecart_rate = fields.Float(string='Ecart rate', digits=dp.get_precision('Account'))
    ecart_net= fields.Float(string='Ecart net', digits=dp.get_precision('Account'))
    ecart_brut= fields.Float(string='Ecart brut', digits=dp.get_precision('Account'))
   
    
    @api.model 
    def create(self, vals): 
        vals['reference'] = self.env['ir.sequence'].get('placement.seq') 
        return super(placement, self).create(vals)
      
    
    
    @api.multi 
    def action_validate(self):
        """ Changes placement to validate.
        @return: True
        """ 
        self.write({'state': 'validate'})
        return True
         
    @api.multi 
    def action_cancel(self):
        """ Changes placement to cancel.
        @return: True
        """ 
        self.write({'state': 'cancel'})
        return True  
      
      
      
      