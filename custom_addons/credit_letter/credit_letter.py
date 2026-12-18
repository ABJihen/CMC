# -*- coding: utf-8 -*-
"""Classes and definitions for credit letter."""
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


class account_invoice(models.Model):
    _order = "id desc"
    _inherit = "account.invoice"
   
    credit_rel_ids = fields.One2many('invoice.credit.letter.rel', 'invoice_id')
  


class invoice_credit_letter_rel(models.Model):

    _name = 'invoice.credit.letter.rel'
    
    invoice_id = fields.Many2one('account.invoice', string='Account invoice', required=True)
    supplier_invoice_number = fields.Char(related='invoice_id.supplier_invoice_number')
    partner_id = fields.Many2one('res.partner', related='invoice_id.partner_id', store=False, string="Supplier")
    credit_letter_id = fields.Many2one('credit.letter', string='Credit letter', required=True)
    amount_allocated = fields.Float(string='Amount allocated', digits=dp.get_precision('Account'),readonly=False)
    amount_total=fields.Float(related='invoice_id.amount_total')
    cc_amount_total = fields.Float(related='invoice_id.cc_amount_total', String="Compagny currency amount")
    currency_id = fields.Many2one('res.currency', related='invoice_id.currency_id',readonly=True,String="Currency")
     
    
    
    @api.multi
    def onchange_invoice_id(self,invoice_id):
       
        invoice = self.env['account.invoice'].browse(invoice_id)
        return {'value': {'amount_allocated': invoice.amount_total}}
       
       
class credit_letter(models.Model):
   
    _name = 'credit.letter'
    _inherit = ['mail.thread']

    @api.one
    @api.depends('amount_open_currency')
    def get_cc_amount_open(self, date=False):    
        date = self.emission_date or time.strftime('%Y-%m-%d')      
        currency_rate=self.env['res.currency.rate'].search([('currency_id','=',self.currency_id.id),('name','<=',date)],limit=1, order='name desc')
        amount=self.amount_open_currency*currency_rate.rate
        self.amount_open=amount 
    
    @api.model
    def _default_company_currency_id(self):
        return self.company_id.currency_id.id
      
    reference = fields.Char('Credit Letter Number')
    state = fields.Selection([('draft', 'Draft'), ('validate', 'Validate'),('cancel', 'Cancel'),], string='Status', readonly=True, select=True, default='draft')
    emission_date = fields.Date('Date emission' ,required=True, track_visibility='onchange')
    user_id = fields.Many2one('res.users', default=lambda self: self.env.user, track_visibility='onchange')
    validate_date = fields.Date('Validate Date',required=True, track_visibility='onchange')
    object_lc = fields.Char('Object',required=True, track_visibility='onchange')
    purchase_order=fields.Char('purchase_order', track_visibility='onchange')
    partner_bank_id = fields.Many2one('res.partner.bank',required=True, track_visibility='onchange')
    partner_bank_name = fields.Char(related='partner_bank_id.acc_number', string ='Bank Num',required=True, track_visibility='onchange')
    journal_id= fields.Many2one('account.journal', related='partner_bank_id.journal_id', store=False,String="Journal")
    currency_id= fields.Many2one('res.currency', related='journal_id.currency',readonly=True, store=False,String="Currency",track_visibility='onchange')
    receipt_bank_date = fields.Date('Receipt bank Date', track_visibility='onchange')
    amount_currency = fields.Float('Amount Currency', track_visibility='onchange')
    date_sent_approved = fields.Date('Date Sent Appoved', track_visibility='onchange')
    date_return_approved = fields.Date('Date Return Appoved', track_visibility='onchange')
    date_reserve = fields.Date('Date reseve', track_visibility='onchange')
    reserve = fields.Boolean('Reserve', track_visibility='onchange')
    amount_open_currency = fields.Float('amount currency',required=True, track_visibility='onchange')
    amount_open = fields.Float(compute="get_cc_amount_open", digits=dp.get_precision('Account'), string='amount',readonly=True, track_visibility='onchange')
    affectation = fields.Float('amount affectation', track_visibility='onchange')
    endo_date = fields.Date('Date ENDO', track_visibility='onchange')
    amount_endo =  fields.Float('amount_endo',required=True, track_visibility='onchange')
    object_editable = fields.Text('Object Editable', track_visibility='onchange')
    invoice_rel_ids = fields.One2many('invoice.credit.letter.rel', 'credit_letter_id', string='sales mans')
    date_sent_approved_endo = fields.Date('Date Sent Appoved ENDO', track_visibility='onchange')
    date_return_approved_endo = fields.Date('Date Return Approved ENDO', track_visibility='onchange')
    swift_num=fields.Integer('Swift Num', track_visibility='onchange')
    intermediate_bank = fields.Char('Intermediate bank', track_visibility='onchange')
    beneficiary_bank = fields.Char('Beneficery bank', track_visibility='onchange')
    date_limit_expedition=fields.Date('Date limit expedition' ,required=True, track_visibility='onchange')
    supplier=fields.Many2one('res.partner', string='supplier', track_visibility='onchange')
    port_export=fields.Char('Port Export', track_visibility='onchange')
    port_destination=fields.Char('Port Destination', track_visibility='onchange')
    ref_lc_bank = fields.Char('Ref Lc Bank', track_visibility='onchange')
    editable=fields.Boolean('editable',default=False, track_visibility='onchange')
    amount_reserve=fields.Float('amount reserve', track_visibility='onchange')
    company_id = fields.Many2one('res.company', string='Company',readonly=True, change_default=True,required=True,default=lambda self: self.env['res.company']._company_default_get('credit.letter'))
    company_currency_id = fields.Many2one('res.currency', string='company currency',default=_default_company_currency_id, related='company_id.currency_id',readonly=True)
   
    
    
    @api.multi
    def onchange_open_currency(self, amount_open_currency):
        return {'value': {'affectation': amount_open_currency}}
   
    @api.model 
    def create(self, vals): 
        vals['reference'] = self.env['ir.sequence'].get('credit.letter.seq') 
        return super(credit_letter, self).create(vals)
    
    
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []
        def _name_get(d):
            reference = d.get('reference','')
            if reference:
                name = '%s' % (reference)
            return (d['id'], name)

        result = []
        for letter in self.browse(cr, user, ids, context=context):
            mydict = {
		'id': letter.id,
		'reference': letter.reference,
		}
	    result.append(_name_get(mydict))
        return result
        
    @api.multi 
    def action_validate(self):
        """ Changes credit letter to validate.
        @return: True
        """ 
        
        if self.amount_endo ==0.0:
	    raise osv.except_osv(_('Warning !'), _(" ERROR The amount ENDO is ZERO!"))
                             
        self.write({'state': 'validate'})
        return True
         
    @api.multi 
    def action_cancel(self):
        """ Changes credit letter to cancel.
        @return: True
        """
        self.write({'state': 'cancel'})
        return True