# -*- coding: utf-8 -*-
import time
from openerp import models, fields, api, _
from openerp.exceptions import except_orm, Warning, RedirectWarning

class res_currency(models.Model):
    _inherit = ['res.currency', 'mail.thread'] 
    _name = "res.currency"
    _description = "Currency"
    
    def _get_conversion_rate(self, cr, uid, from_currency, to_currency, context=None):
        if context is None:
            context = {}
        ctx = context.copy()
        from_currency = self.browse(cr, uid, from_currency.id, context=ctx)
        to_currency = self.browse(cr, uid, to_currency.id, context=ctx)

        if from_currency.rate == 0 or to_currency.rate == 0:
            date = context.get('date', time.strftime('%Y-%m-%d'))
            if from_currency.rate == 0:
                currency_symbol = from_currency.symbol
            else:
                currency_symbol = to_currency.symbol
            raise except_orm(_('Error'), _('No rate found \n' \
                    'for the currency: %s \n' \
                    'at the date: %s') % (currency_symbol, date))
        return from_currency.rate/to_currency.rate
    
    
    
    def _get_sale_conversion_rate(self, to_currency): 
        if self.current_sale_currency_rate > 0:
            return self.current_sale_currency_rate
        else:
           return  self._get_conversion_rate(self,to_currency)
     
    
    def compute_sale_conversion(self, from_amount, to_currency, round=True):
        """ Convert `from_amount` from currency `self` to `to_currency`. """
        assert self, "compute from unknown currency"
        assert to_currency, "compute to unknown currency"
        # apply conversion rate
        if self == to_currency:
            to_amount = from_amount
        else:
            to_amount = from_amount * self._get_sale_conversion_rate(to_currency)
        # apply rounding
        return to_currency.round(to_amount) if round else to_amount
    
    
    def get_sale_currency_rate(self, date=False):    
        date = date or time.strftime('%Y-%m-%d')      
        currency_rate=self.env['res.sale.currency.rate'].search([('currency_id','=',self.id),('date_sale_currency_rate','<=',date)],limit=1, order='date_sale_currency_rate desc')
        return currency_rate.sale_currency_rate
   
    @api.one
    def current_sale_currency_rate(self, date=False):    
        date = date or time.strftime('%Y-%m-%d')      
        currency_rate=self.env['res.sale.currency.rate'].search([('currency_id','=',self.id),('date_sale_currency_rate','<=',date)],limit=1, order='date_sale_currency_rate desc')
        self.current_sale_currency_rate= currency_rate.sale_currency_rate
    
    @api.one
    def _get_sale_rate_message_ids(self):        
        model='res.sale.currency.rate'
        if self.id:
            self._cr.execute("SELECT id FROM res_sale_currency_rate WHERE currency_id = %s", (self.id,))
            rates_ids = [mess[0] for mess in self._cr.fetchall()]
            fol_obj = self.env['mail.message']
            self.message_sale_rate_ids = fol_obj.search([('model', '=', model), ('res_id', 'in', rates_ids), ('parent_id','!=',False)])
    
    @api.one
    def _get_purchase_rate_message_ids(self):  
        model='res.currency.rate'
        if self.id:
            self._cr.execute("SELECT id FROM res_currency_rate WHERE currency_id = %s", (self.id,))
            rates_ids = [mess[0] for mess in self._cr.fetchall()]
            fol_obj = self.env['mail.message']
            self.message_purchase_rate_ids = fol_obj.search([('model', '=', model), ('res_id', 'in', rates_ids), ('parent_id','!=',False)])
        
    
    
    current_sale_currency_rate = fields.Float(compute=current_sale_currency_rate, string='Current Sale Currency Rate', digits=(12,6),
            help='The rate of the sale currency to the currency of rate 1.',  track_visibility='onchange')
    sale_rate_ids = fields.One2many('res.sale.currency.rate', 'currency_id', string='Sale Rates')   
    message_sale_rate_ids = fields.One2many('mail.message',compute='_get_sale_rate_message_ids', string='Sale Messages')
    message_purchase_rate_ids = fields.One2many('mail.message',compute='_get_purchase_rate_message_ids', string='Purchase Messages')
   


class res_company(models.Model):   
    _inherit = 'res.company'  

    @api.model
    def _default_get_euro(self):        
        currency =  self.env['res.currency'].search([('name', '=','EUR')])
        return currency[0]
    
    sale_price_currency_id = fields.Many2one('res.currency', string='Sale Price Currency', default=_default_get_euro, required=True)
    sale_price_currency_rate = fields.Float(string='Rate sale currency', related='sale_price_currency_id.current_sale_currency_rate', digits=(12,6))
    info_douane = fields.Char(string='Information douanier')
    capital = fields.Char(string='Capital')


class res_sale_currency_rate(models.Model):
    _name = "res.sale.currency.rate"
    _description = "Sale Currency Rate"
    _inherit = ['mail.thread']

    
    currency_id = fields.Many2one('res.currency', string='Currency', readonly=True)
    date_sale_currency_rate = fields.Date(string='Date sale currency rate', default=lambda *a: time.strftime('%Y-%m-%d'), required=True, select=True, track_visibility='always')
    sale_currency_rate = fields.Float(string='Rate sale currency', digits=(12,6), help='The rate of the sale currency to the currency of rate 1', track_visibility='onchange')
       
    _sql_constraints = [ ('unique_date_currency_id', 'unique (date_sale_currency_rate,currency_id)', "The date is unique"),  ]
    


class res_currency_rate(models.Model):
    _inherit = ["res.currency.rate", 'mail.thread']
 
    name = fields.Datetime(track_visibility='always')
    rate = fields.Float(track_visibility='onchange')





   
  
