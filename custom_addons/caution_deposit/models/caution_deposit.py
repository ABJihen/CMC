# -*- encoding: utf-8 -*-
##############################################################################
# For copyright and license notices, see __openerp__.py file in root directory
##############################################################################

from openerp import models, fields, api
from openerp.tools.translate import _
from openerp.exceptions import except_orm, Warning, RedirectWarning
import openerp.addons.decimal_precision as dp
from openerp import exceptions
from datetime import datetime
from datetime import timedelta
import time


class caution_deposit_type(models.Model):
    _name = 'caution.deposit.type'
    _inherit = ['mail.thread']

    code = fields.Char(string='Code Caution', track_visibility='onchange')
    name = fields.Char(string='Type Caution', track_visibility='onchange')
        
class caution_deposit_move(models.Model):
    _name = 'caution.deposit.move'
    _inherit = ['mail.thread']

    date = fields.Datetime(string='Date', default=lambda *a: time.strftime('%Y-%m-%d 00:00:00'), track_visibility='onchange')
    amount = fields.Float(string='Amount', digits=dp.get_precision('Account'), track_visibility='onchange')
    deposit_id = fields.Many2one(comodel_name='caution.deposit', string='Deposit', track_visibility='onchange')
    
    _order = 'date desc'

        
class caution_deposit(models.Model):
    _name = 'caution.deposit'
    _inherit = ['mail.thread']

    def get_purchase_currency_rate(self, date=False):    
        date = self.open_date or time.strftime('%Y-%m-%d')      
        currency_rate=self.env['res.currency.rate'].search([('currency_id','=',self.currency_id.id),('name','<=',date)],limit=1, order='name desc')
        return currency_rate.rate
        
    @api.one
    @api.depends('partner', 'customer', 'supplier')
    def _partner_type(self):
        if self.partner:
	    if self.partner.customer == True and self.partner.supplier == False:
		self.partner_type = True
	    elif self.partner.supplier == True and self.partner.customer == False:
		self.partner_type = True
	    elif self.customer == True or self.supplier==True:
		self.partner_type = True		
	    else:
		self.partner_type = False   
		
    @api.one
    @api.depends('amount')
    def _compute_amount(self):
        amount = 0.0
        if self.move_ids:
            for move in self.move_ids:
                amount = amount + move.amount
        balance = self.amount - amount
        self.balance = balance
        self.hands_raised = amount
        
    @api.one
    @api.depends('amount', 'currency_id', 'partner', 'open_date', 'customer', 'supplier', 'balance')
    def _cc_amount_all(self):
        company = self.env['res.company']
        if self.currency_id and company.currency_id == self.currency_id:
            self.cc_amount = self.amount
            self.cc_balance = self.balance
            self.rate =1
        else:
            if self.partner.customer == True and self.partner.supplier == False:
                currency_rate=self.currency_id.get_sale_currency_rate(self.open_date)
                self.rate=currency_rate
                self.cc_amount = currency_rate*self.amount
                self.cc_balance = currency_rate*self.balance
            elif self.partner.supplier == True and self.partner.customer == False:
                currency_rate=self.get_purchase_currency_rate(self.open_date)
                self.rate=currency_rate
                self.cc_amount = currency_rate*self.amount
                self.cc_balance = currency_rate*self.balance
            elif self.supplier == True and self.customer == False:
                currency_rate=self.get_purchase_currency_rate(self.open_date)
                self.rate=currency_rate
                self.cc_amount = currency_rate*self.amount
                self.cc_balance = currency_rate*self.balance
            elif self.customer == True and self.supplier == False:
                currency_rate=self.currency_id.get_sale_currency_rate(self.open_date)
                self.rate=currency_rate
                self.cc_amount = currency_rate*self.amount
                self.cc_balance = currency_rate*self.balance
            else:
                self.cc_amount = 0.0
                self.cc_balance = 0.0
                self.rate = 0.0
        		                   
    name = fields.Char(string='Number', track_visibility='onchange')
    partner = fields.Many2one(comodel_name='res.partner', string='Partner', track_visibility='onchange')
    customer = fields.Boolean(string='Customer')
    supplier = fields.Boolean(string='Supplier')
    partner_type = fields.Boolean(compute="_partner_type", string='Partner Type')
    edit = fields.Boolean(string='Edit', track_visibility='onchange')
    bank = fields.Many2one(comodel_name='res.partner.bank', string='Bank', track_visibility='onchange')
    open_date = fields.Date(string='Open Date', default=fields.Date.today(), track_visibility='onchange')
    closed_date = fields.Date(string='Closed Date', track_visibility='onchange')
    receipt_date = fields.Date(string='Receipt Date', track_visibility='onchange')
    returned_date = fields.Date(string='Returned Date', track_visibility='onchange')
    type = fields.Many2one(comodel_name='caution.deposit.type', string='Type', track_visibility='onchange')
    amount = fields.Float(string='Start Amount', digits=dp.get_precision('Account'), track_visibility='onchange')
    currency_id = fields.Many2one(comodel_name='res.currency', string='Currecny', track_visibility='onchange')
    secondary_currency_id = fields.Many2one(comodel_name='res.currency', string='Secondary Currency', track_visibility='onchange')
    amount_secondary_currency = fields.Float(string='Amount Secondary Currency', digits=dp.get_precision('Account'), track_visibility='onchange')
    number_business = fields.Char(string='Number Business', track_visibility='onchange')
    cc_amount = fields.Float(compute="_cc_amount_all", digits=dp.get_precision('Account'),string='Company Cur. Total', store=True, readonly=True, multi=True, track_visibility='onchange')
    purchase_order = fields.Many2one(comodel_name='purchase.order', string='Purchase order', track_visibility='onchange')
    number_import_folder = fields.Char(string='Number Import Folder', track_visibility='onchange')
    rate = fields.Float(compute="_cc_amount_all", digits=dp.get_precision('Account'),string='Rate', store=True, readonly=True, multi=True, track_visibility='onchange')
    state = fields.Selection(selection=[('alive', 'Alive'),('received', 'Received'),('expired', 'Expired'),('closed', 'Closed'),('returned', 'Returned'),('cancel', 'Cancel')], default='alive', track_visibility='onchange')
    action = fields.Text(string='Action', track_visibility='onchange')
    business = fields.Text(string='Business', track_visibility='onchange')
    site = fields.Text(string='Site', track_visibility='onchange') 
    move_ids = fields.One2many(comodel_name='caution.deposit.move', string='Money Moves', inverse_name='deposit_id', track_visibility='onchange')
    balance = fields.Float(compute="_compute_amount", digits=dp.get_precision('Account'), string='Balance', readonly=True, default=0.0, multi=True, track_visibility='onchange')
    cc_balance = fields.Float(compute="_cc_amount_all", digits=dp.get_precision('Account'),string='Amount', readonly=True, store=True, multi=True, track_visibility='onchange')
    code_type = fields.Char(string='Code', related='type.code', relation='caution.deposit.type', readonly=1, track_visibility='onchange')
    hands_raised = fields.Float(compute="_compute_amount", digits=dp.get_precision('Account'), string='Hands Raised', readonly=True, default=0.0, multi=True, track_visibility='onchange') 
    
    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].get('caution.deposit')
        return super(caution_deposit, self).create(vals)
        
    @api.multi         
    def action_closed(self):
        """ Changes state to closed.
        @return: True
        """
        self.write({'state': 'closed'})
        return True

    @api.multi         
    def action_returned(self):
        """ Changes state to returned.
        @return: True
        """
        self.write({'state': 'returned'})
        return True
        
    @api.multi         
    def action_cancel(self):
        """ Changes state to cancel.
        @return: True
        """
        self.write({'state': 'cancel'})
        return True
        
    @api.multi         
    def action_expired(self):
        """ Changes state to expired.
        @return: True
        """
        self.write({'state': 'expired'})
        return True

    @api.multi         
    def action_received(self):
        """ Changes state to received.
        @return: True
        """
        self.write({'state': 'received'})
        return True      