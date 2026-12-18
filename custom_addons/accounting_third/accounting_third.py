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


class account_invoice(models.Model):
    _order = "id desc"
    _inherit = "account.invoice"
    
    @api.one 
    def _get_analytic_account(self):
        
        invoice_line_ids = self.env['account.invoice.line'].search([('invoice_id', 'in', [self.id])])
        
        account=''
        for line in invoice_line_ids:
	    
	    if line.account_analytic_id:
	        if line.account_analytic_id.name in account:
	            account=account
	        else:  
	            account= account +" / "+ line.account_analytic_id.name 
                    	       
        self.analytic_account = account
    
    
    
    
    invoice_slip_ids = fields.Many2many('invoice.slip', 'invoice_slip_rel', 'invoice_id', 'invoice_slip_id',  string='Account Invoice', readonly=True)
    date_sent = fields.Date('Sent Date',default=lambda *a: time.strftime('%Y-%m-%d'))
    analytic_account = fields.Char(compute='_get_analytic_account', string='Analytic Compte', store=True)    
    state_approved = fields.Boolean(string='Status',default=False)

class invoice_slip(models.Model):
   
    _name = 'invoice.slip'
    _inherit = ['mail.thread']

    
        
    slip_invoice_num = fields.Char('Num Bordereau' )
    date_slip = fields.Date(string='Date',select=True, default=lambda *a: time.strftime('%Y-%m-%d'))
    state = fields.Selection([('draft', 'Draft'),('partially','Partially Approved'), ('approved', 'Approved'),('cancel', 'Cancel')], string='Status', readonly=True, select=True, default='draft')
    invoice_ids = fields.Many2many('account.invoice', 'invoice_slip_rel','invoice_slip_id','invoice_id', string='Account Invoice', readonly=False, domain=[('type','=','in_invoice'),('state','in',['open','paid'])])
    recepie_id = fields.Many2one('res.users',string='recipient')
    user_id = fields.Many2one('res.users', default=lambda self: self.env.user)
    
    

      
    @api.model 
    def create(self, vals): 
        vals['slip_invoice_num'] = self.env['ir.sequence'].get('invoice.slip.seq') 
	return super(invoice_slip, self).create(vals)
    
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []
        def _name_get(d):
            slip_invoice_num = d.get('slip_invoice_num','')
            if slip_invoice_num:
                name = '%s' % (slip_invoice_num)
            return (d['id'], name)

        result = []
        for slip in self.browse(cr, user, ids, context=context):
            mydict = {
		'id': slip.id,
		'slip_invoice_num': slip.slip_invoice_num,
		}
	    result.append(_name_get(mydict))
        return result      
    
    @api.multi 
    def action_approved(self):
        """ Changes voucher state to replace.change state invoice to approved
        @return: True
        """
        
        if self.invoice_ids:
            for invoice in self.invoice_ids:
	        invoice.write({'state_approved': True }) 
        self.write({'state': 'approved'})
        return True
        
    @api.multi         
    def action_cancel(self):
        """ Changes  state to cancel.
        @return: True
        """
        if self.invoice_ids:
            for invoice in self.invoice_ids:
	        invoice.write({'state_approved': False})  
       
        self.write({'state': 'cancel'})
        return True 
    
    @api.multi         
    def action_partialy(self):
        """ Changes  state to cancel.
        @return: True
        """
        self.write({'state': 'partially'})
        return True 
      
    
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []
        def _name_get(d):
            slip_invoice_num = d.get('slip_invoice_num','')
            if slip_invoice_num:
                name = '%s' % (slip_invoice_num)
            return (d['id'], name)

        result = []
        for slip in self.browse(cr, user, ids, context=context):
            mydict = {
		'id': slip.id,
		'slip_invoice_num': slip.slip_invoice_num,
		}
	    result.append(_name_get(mydict))
        return result  
# report supplier invoice
class report_supplier_invoice(models.Model):

    _name='report.supplier.invoice'
    _description='Report'
    _auto=False    
    
    
    id=fields.Integer(string='id',readonly=True)
    number=fields.Char(string='Number',readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    supplier_invoice_number=fields.Char(string='RS FRS',readonly=True,digits=dp.get_precision('Account')) 
    date_invoice=fields.Datetime(string='DATE',readonly=True)
    cc_amount_untaxed=fields.Float(string='cc amount untaxed', readonly=True,digits=dp.get_precision('Account'))
    cc_amount_tax=fields.Float(string='cc Amount Tax',readonly=True,digits=dp.get_precision('Account'))
    cc_amount_total=fields.Float(string='cc Amount Total',readonly=True,digits=dp.get_precision('Account'))
    cc_residual=fields.Float(string='cc Residual',readonly=True,digits=dp.get_precision('Account'))
    cc_reglement=fields.Float(string='Reglement',readonly=True,digits=dp.get_precision('Account'))
    amount_untaxed=fields.Float(string='cc amount untaxed cur', readonly=True,digits=dp.get_precision('Account'))
    amount_tax=fields.Float(string='cc Amount Tax cur',readonly=True,digits=dp.get_precision('Account'))
    amount_total=fields.Float(string='cc Amount Total cur',readonly=True,digits=dp.get_precision('Account'))
    residual=fields.Float(string='cc Residual cur',readonly=True,digits=dp.get_precision('Account'))
    reglement=fields.Float(string='Reglement cur',readonly=True,digits=dp.get_precision('Account'))
    currency=fields.Many2one('res.currency',string='Currency',readonly=True)
    reference = fields.Char(string='REF',readonly=True)
    analytic_account = fields.Char(string='analytic_account',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_supplier_invoice')
        cr.execute("""
            CREATE OR REPLACE VIEW report_supplier_invoice AS (      
            SELECT 
            
                i.id as id,
                p.ref as reference,
                i.partner_id as partner_id,
                i.number as number, 
                i.supplier_invoice_number as supplier_invoice_number, 
                i.date_invoice as date_invoice , 
                i.cc_amount_untaxed as cc_amount_untaxed, 
                i.cc_amount_tax as cc_amount_tax, 
                i.cc_amount_total as cc_amount_total,
                i.residual* i.rate as cc_residual,
                (i.amount_total-i.residual)* i.rate as cc_reglement,
                i.amount_untaxed as amount_untaxed, 
                i.amount_tax as amount_tax, 
                i.amount_total as amount_total,
                i.residual as residual,
                i.amount_total-i.residual as reglement,
                i.currency_id as currency,
                i.analytic_account as analytic_account
           FROM
                account_invoice i,res_partner p ,res_currency r
           
           WHERE 
                i.partner_id=p.id
                and i.currency_id=r.id
                and i.type='in_invoice'
                and i.state in ('open','paid')
            )""")

    
   
   
# etat traite encaisse customer


class report_bill_cashing(models.Model):

    _name='report.bill.cashing'
    _description='Report'
    _auto=False    
    
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date',readonly=True)
    bank_transmitter=fields.Many2one('res.bank',string='Supplier',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    amount = fields.Float(string='Amount',readonly=True,digits=dp.get_precision('Account'))
    journal_id=fields.Many2one('account.journal',string='Journal',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_bill_cashing')
        cr.execute("""
            CREATE OR REPLACE VIEW report_bill_cashing AS (      
            SELECT
                        min(v.id) as id,
                        v.due_date as date,
                        v.bank_transmitter as bank_transmitter,
                        to_char(date_trunc('year',v.due_date), 'YYYY') as year,
                        to_char(date_trunc('month',v.due_date), 'MM') as month,
                        to_char(date_trunc('day',v.due_date), 'YYYY-MM-DD') as day,
                        sum(v.amount) as amount,
                        v.journal_id as journal_id
                        
                    FROM
                         account_voucher v,
                         res_bank r, 
                         account_journal j
                      
                    WHERE 
                        v.journal_id=j.id 
                        and j.name like 'TRAITE%' 
                        and v.type not in ('draft','unpaid','returned','replaced')
                        and v.bank_transmitter=r.id
                        and v.type='receipt'
                        and v.due_date > CURRENT_DATE



                    Group by
                    v.due_date,v.bank_transmitter,v.journal_id
                       
                        
               )
        """)

# etat traite decaisse supplier


class report_bill_supplier(models.Model):

    _name='report.bill.supplier'
    _description='Report'
    _auto=False    
    
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date',readonly=True)
    bank_transmitter=fields.Many2one('res.bank',string='Supplier',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    amount = fields.Float(string='Amount',readonly=True,digits=dp.get_precision('Account'))
    journal_id=fields.Many2one('account.journal',string='Journal',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_bill_supplier')
        cr.execute("""
            CREATE OR REPLACE VIEW report_bill_supplier AS (      
            SELECT
                        min(v.id) as id,
                        v.due_date as date,
                        v.bank_transmitter as bank_transmitter,
                        to_char(date_trunc('year',v.due_date), 'YYYY') as year,
                        to_char(date_trunc('month',v.due_date), 'MM') as month,
                        to_char(date_trunc('day',v.due_date), 'YYYY-MM-DD') as day,
                        sum(v.amount) as amount,
                        v.journal_id as journal_id
                        
                    FROM
                         account_voucher v,
                         res_bank r, 
                         account_journal j
                      
                    WHERE 
                        v.journal_id=j.id 
                        and j.name like 'TRAITE%' 
                        and v.type not in ('draft','unpaid','returned','replaced')
                        and v.bank_transmitter=r.id
                        and v.type='payment'
                        and v.due_date > CURRENT_DATE



                    Group by
                    v.due_date,v.bank_transmitter,v.journal_id
                       
                        
               )
        """)

# commitment and recipe


class commitment_check(models.Model):

    _name = 'commitment.check'
    _description='Report'
    _auto=False
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date',readonly=True)
    check = fields.Char(string='Check',readonly=True)
    journal_id = fields.Many2one('account.journal',string='Journal',readonly=True)
    amount_check = fields.Float(string='total_check',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    a = fields.Char(string='a',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'commitment_check')
        cr.execute("""
            CREATE OR REPLACE VIEW commitment_check AS (      
            SELECT min(v.id) as id,
                   COALESCE(sum(aml.debit),0)  as amount_check,
                   v.date as date,
                   to_char(date_trunc('year',v.date), 'YYYY') as year,
                   to_char(date_trunc('month',v.date), 'MM') as month,
                   to_char(date_trunc('day',v.date), 'YYYY-MM-DD') as day,
                   'a'::character varying as a,
                   'A-Cheque'::character varying As check
            FROM 
                   account_move_line aml 
           
                   LEFT OUTER JOIN account_move am ON (aml.move_id= am.id)   
                   LEFT OUTER JOIN account_voucher v ON (v.move_id=am.id)
                   LEFT OUTER JOIN account_journal j ON (j.id=v.journal_id)
           
           WHERE
            
             
                   j.name like 'CHEQ%' 
                   and v.state in ('posted')
                   and v.type = 'payment'
                   group by v.date

                      
               )
        """)
 
class commitment_leasing(models.Model):

    _name = 'commitment.leasing'
    _description='Report'
    _auto=False
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date',readonly=True)
    leasing = fields.Char(string='Check',readonly=True)
    journal_id = fields.Many2one('account.journal',string='Journal',readonly=True)
    amount_leasing = fields.Float(string='total_check',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    b = fields.Char(string='b',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'commitment_leasing')
        cr.execute("""
            CREATE OR REPLACE VIEW commitment_leasing AS (      
            SELECT min(v.id) as id,
                   COALESCE(sum(aml.debit),0)  as amount_leasing,
                   v.date as date,
                   to_char(date_trunc('year',v.date), 'YYYY') as year,
                   to_char(date_trunc('month',v.date), 'MM') as month,
                   to_char(date_trunc('day',v.date), 'YYYY-MM-DD') as day,
                   'b'::character varying as b,
                   'B-Leasing'::character varying As leasing
            FROM 
                   account_move_line aml 
           
                   LEFT OUTER JOIN account_move am ON (aml.move_id= am.id)   
                   LEFT OUTER JOIN account_voucher v ON (v.move_id=am.id)
                   LEFT OUTER JOIN account_journal j ON (j.id=v.journal_id)
           
           WHERE
            
             
                   j.name like 'Leasin%' 
                   and v.state in ('posted')
                   and v.type = 'payment'
                   group by v.date

                      
               )
        """) 
  
       
class commitment_traite(models.Model):

    _name = 'commitment.traite'
    _description='Report'
    _auto=False
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date',readonly=True)
    traite = fields.Char(string='Traite',readonly=True)
    journal_id = fields.Many2one('account.journal',string='Journal',readonly=True)
    amount_traite = fields.Float(string='total_traite',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    c = fields.Char(string='c',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'commitment_traite')
        cr.execute("""
            CREATE OR REPLACE VIEW commitment_traite AS (      
            SELECT min(v.id) as id,
                   COALESCE(sum(aml.debit),0) as amount_traite,
                   v.date as date,
                   to_char(date_trunc('year',v.date), 'YYYY') as year,
                   to_char(date_trunc('month',v.date), 'MM') as month,
                   to_char(date_trunc('day',v.date), 'YYYY-MM-DD') as day,
                   'c'::character varying as c,
                   'C-Traite'::character varying As traite
            FROM 
                   account_move_line aml 
           
                   LEFT OUTER JOIN account_move am ON (aml.move_id= am.id)   
                   LEFT OUTER JOIN account_voucher v ON (v.move_id=am.id)
                   LEFT OUTER JOIN account_journal j ON (j.id=v.journal_id)
           
            WHERE
            
                  
                   j.name like 'TRAITE%' 
                   and v.state in ('posted')
                   and v.type = 'payment'
                   group by v.date
                      
               )
        """)    
	
	
class commitment_local_virement(models.Model):

    _name = 'commitment.local.virement'
    _description='Report'
    _auto=False
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date',readonly=True)
    virement_local = fields.Char(string='Local Virement',readonly=True)
    journal_id = fields.Many2one('account.journal',string='Journal',readonly=True)
    amount_local_virement = fields.Float(string='total_local',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    d = fields.Char(string='d',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'commitment_local_virement')
        cr.execute("""
            CREATE OR REPLACE VIEW commitment_local_virement AS (      
             SELECT min(v.id) as id,
                   COALESCE(sum(aml.debit),0) as amount_local_virement,
                   v.date as date,
                   to_char(date_trunc('year',v.date), 'YYYY') as year,
                   to_char(date_trunc('month',v.date), 'MM') as month,
                   to_char(date_trunc('day',v.date), 'YYYY-MM-DD') as day,
                   'd'::character varying as d,
                   'D-Virement Locaux'::character varying As virement_local
            FROM 
                   res_partner p,res_country c, account_move_line aml 
           
                   LEFT OUTER JOIN account_move am ON (aml.move_id= am.id)   
                   LEFT OUTER JOIN account_voucher v ON (v.move_id=am.id)
                   LEFT OUTER JOIN account_journal j ON (j.id=v.journal_id)           
           
            WHERE
               
                  v.partner_id=p.id
                   and p.country_id=c.id
                   and c.id in (select res_country.id from res_company ,res_country,res_partner 
                                where res_company.partner_id=res_partner.id
                                      and res_partner.country_id=res_country.id)                 
                   and j.name not like ('TRAITE%') and j.name not like ('CHEQ%') and j.name not like ('CAISS%') and j.name not like ('Leasin%') and j.name not like ('RETENU%')
                   and v.state in ('posted')
                   and v.type = 'payment'
                   group by v.date

                      
               )
        """)   



class commitment_external_virement(models.Model):

    _name = 'commitment.external.virement'
    _description='Report'
    _auto=False
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date',readonly=True)
    virement_external = fields.Char(string='External Virement',readonly=True)
    journal_id = fields.Many2one('account.journal',string='Journal',readonly=True)
    amount_external_virement = fields.Float(string='total_external',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    e = fields.Char(string='e',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'commitment_external_virement')
        cr.execute("""
            CREATE OR REPLACE VIEW commitment_external_virement AS (      
            SELECT min(v.id) as id,
                   COALESCE(sum(aml.debit),0) as amount_external_virement,
                   v.date as date,
                   to_char(date_trunc('year',v.date), 'YYYY') as year,
                   to_char(date_trunc('month',v.date), 'MM') as month,
                   to_char(date_trunc('day',v.date), 'YYYY-MM-DD') as day,
                   'e'::character varying as e,
                   'E- Virement Etrangers'::character varying As virement_external
             FROM 
                   res_partner p,res_country c, account_move_line aml 
           
                   LEFT OUTER JOIN account_move am ON (aml.move_id= am.id)   
                   LEFT OUTER JOIN account_voucher v ON (v.move_id=am.id)
                   LEFT OUTER JOIN account_journal j ON (j.id=v.journal_id)   
           
            WHERE
            
                   
                   v.partner_id=p.id
                   and p.country_id=c.id
                   and c.id not in (select res_country.id from res_company ,res_country,res_partner 
                                where res_company.partner_id=res_partner.id
                                      and res_partner.country_id=res_country.id)                 
                   and j.name not like ('TRAITE%') and j.name not like ('CHEQ%') and j.name not like ('CAISS%') and j.name not like ('Leasin%') and j.name not like ('RETENU%')
                   and v.state  in ('posted')
                   and v.type = 'payment'
                   group by v.date
                      
               )
        """)   



class commitment(models.Model):

    _name = 'commitment'
    _description='Report'
    _auto=False
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date',readonly=True)
    committment = fields.Char(string='committment',readonly=True)
    amount_commitement = fields.Float(string='total committment',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    f = fields.Char(string='f',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'commitment')
        cr.execute("""
            CREATE OR REPLACE VIEW commitment AS (      
            SELECT min(v.id) as id,
                   COALESCE(sum(aml.debit),0) as amount_commitement,
                   v.date as date,
                   to_char(date_trunc('year',v.date), 'YYYY') as year,
                   to_char(date_trunc('month',v.date), 'MM') as month,
                   to_char(date_trunc('day',v.date), 'YYYY-MM-DD') as day,
                   'f'::character varying as f,
                   'F-Engagement'::character varying As committment
            FROM 
                   account_move_line aml 
           
                   LEFT OUTER JOIN account_move am ON (aml.move_id= am.id)   
                   LEFT OUTER JOIN account_voucher v ON (v.move_id=am.id)
                    
           
            WHERE
         
                   v.state  in ('posted')
                   and v.type = 'payment'
                   group by v.date
                      
               )
        """)   



class turnover(models.Model):

    _name = 'turnover'
    _description='Report'
    _auto=False
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date due',readonly=True)
    turnover = fields.Char(string='turnover',readonly=True)
    amount_turnover = fields.Float(string='total turnover',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    g = fields.Char(string='g',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'turnover')
        cr.execute("""
            CREATE OR REPLACE VIEW turnover AS (      
            SELECT
                        min(i.id) as id,
                        i.date as date,
                        to_char(date_trunc('year',i.date), 'YYYY') as year,
                        to_char(date_trunc('month',i.date), 'MM') as month,
                        to_char(date_trunc('day',i.date), 'YYYY-MM-DD') as day,
                        COALESCE(sum(i.cc_amount_total),0) as amount_turnover,
                        'g'::character varying as g,
                        'G-Recettes(ventes)'::character varying As turnover
                    FROM
                        report_invoice_refund i                          
                    WHERE 
                        i.type in ('out_invoice','out_refund') 
                        and i.state not in ('draft', 'cancel')
                    GROUP BY 
                         i.date
                      
               )
        """)   




	
	
class report_commitment_receipe(models.Model):

    _name = 'report.commitment.receipe'
    _description='Report'
    _auto=False
    _order='id desc'
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date',readonly=True)
    designation = fields.Char(string='Designation',readonly=True)
    total = fields.Float(string='Total',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    trie = fields.Char(string='trie',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_commitment_receipe')
        cr.execute("""
            CREATE OR REPLACE VIEW report_commitment_receipe AS (      
           
            SELECT 
                   CAST (('1' || c.id) AS INTEGER) as id,
                   c.amount_check as total,
                   c.date,
                   c.year as year,
                   c.month as month,
                   c.day as day,
                   c.check as designation,
                   c.a as trie
            FROM 
                   
                   commitment_check c
            
            UNION
            
            SELECT 
                   CAST (('2' || cl.id) AS INTEGER) as id,
                   cl.amount_leasing as total,
                   cl.date,
                   cl.year as year,
                   cl.month as month,
                   cl.day as day,
                   cl.leasing as designation,
                   cl.b as trie
            FROM 
                   
                   commitment_leasing cl      
            
            
            UNION
            
            SELECT 
                   CAST (('3' || t.id) AS INTEGER) as id,
                   t.amount_traite as total,
                   t.date as date,
                   t.year as year,
                   t.month as month,
                   t.day as day,
                   t.traite as designation,
                   t.c as trie
            FROM 
                   
                   commitment_traite t
               
               
            UNION
            
            SELECT 
                   CAST (('4' || l.id) AS INTEGER) as id,
                   l.amount_local_virement as total,
                   l.date as date,
                   l.year as year,
                   l.month as month,
                   l.day as day,
                   l.virement_local as designation,
                   l.d as trie
            FROM 
                   
                   commitment_local_virement l   
               
               
            UNION
            
             SELECT 
                   CAST (('5' || e.id) AS INTEGER) as id,
                   e.amount_external_virement as total,
                   e.date as date,
                   e.year as year,
                   e.month as month,
                   e.day as day,
                   e.virement_external as designation,
                   e.e as trie
            FROM 
                   
                   commitment_external_virement e 
               
             UNION
            
             SELECT 
                   CAST (('6' || v.id) AS INTEGER) as id,
                   v.amount_commitement as total,
                   v.date as date,
                   v.year as year,
                   v.month as month,
                   v.day as day,
                   v.committment as designation,
                   v.f as trie
            FROM 
                   
                   commitment v 
                   
                   
            UNION
            
             SELECT 
                   CAST (('7' || tv.id) AS INTEGER) as id,
                   tv.amount_turnover as total,
                   tv.date as date,
                   tv.year as year,
                   tv.month as month,
                   tv.day as day,
                   tv.turnover as designation,
                   tv.g as trie
            FROM 
                   
                   turnover tv       
               
               
               
               )
        """)    	
	


#oustanding supplier aproved local
class outsanding_supplier_approved_local(models.Model):

    _name='outsanding.supplier.approved.local'
    _description=' outsanding supplier local'
    _auto=False


    id=fields.Integer(string='id',readonly=True)
    type = fields.Char('Type', size=128, readonly=True)
    date=fields.Date(string='Date',readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    amount_approved = fields.Float(string='Amount approved',readonly=True,digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'outsanding_supplier_approved_local')
        cr.execute("""
            CREATE OR REPLACE VIEW outsanding_supplier_approved_local AS (
            SELECT
                        min(fact.id) as id,
                        'Local'::character varying  as type,
                        fact.partner_id as partner_id,
                        fact.date_invoice as date,
                        to_char(date_trunc('year',fact.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',fact.date_invoice), 'MM') as month,
                        to_char(date_trunc('day',fact.date_invoice), 'YYYY-MM-DD') as day,
                        sum(fact.cc_amount_total) as amount_approved
            FROM        account_invoice fact, res_partner rp1
            WHERE       fact.state='open'
            AND         fact.type='in_invoice'
            AND         fact.partner_id=rp1.id
            AND         rp1.country_id in (select rp.country_id from res_company rc ,res_partner rp
                                where rc.partner_id=rp.id and rc.id = fact.company_id)
            AND         fact.id in (select inv_slip.invoice_id from invoice_slip_rel inv_slip, invoice_slip ins
                                    where ins.id=inv_slip.invoice_slip_id and ins.state='approved')
            GROUP BY fact.date_invoice,fact.partner_id

               )
        """)




#oustanding supplier aproved local
class outsanding_supplier_not_approved_local(models.Model):

    _name='outsanding.supplier.not.approved.local'
    _description=' outsanding supplier local'
    _auto=False


    id=fields.Integer(string='id',readonly=True)
    type = fields.Char('Type', size=128, readonly=True)
    date=fields.Date(string='Date',readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    amount_not_approved = fields.Float(string='Amount not approved',readonly=True,digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'outsanding_supplier_not_approved_local')
        cr.execute("""
            CREATE OR REPLACE VIEW outsanding_supplier_not_approved_local AS (
            SELECT
                        min(fact.id) as id,
                        'Local'::character varying  as type,
                        fact.partner_id as partner_id,
                        fact.date_invoice as date,
                        to_char(date_trunc('year',fact.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',fact.date_invoice), 'MM') as month,
                        to_char(date_trunc('day',fact.date_invoice), 'YYYY-MM-DD') as day,
                        sum(fact.cc_amount_total) as amount_not_approved
            FROM        account_invoice fact, res_partner rp1
            WHERE       fact.state='open'
            AND         fact.type='in_invoice'
            AND         fact.partner_id=rp1.id
            AND         rp1.country_id in (select rp.country_id from res_company rc ,res_partner rp
                                where rc.partner_id=rp.id and rc.id = fact.company_id)
            AND         fact.id not in (select inv_slip.invoice_id from invoice_slip_rel inv_slip, invoice_slip ins
                                    where ins.id=inv_slip.invoice_slip_id and ins.state='approved')
            GROUP BY fact.date_invoice,fact.partner_id

               )
        """)


#oustanding supplier  local
class outsanding_supplier_local(models.Model):

    _name='outsanding.supplier.local'
    _description='outsanding supplier local'
    _auto=False


    id=fields.Integer(string='id',readonly=True)
    type = fields.Char('Type', size=128, readonly=True)
    date=fields.Date(string='Date',readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    amount_oustanding = fields.Float(string='Amount outsanding',readonly=True,digits=dp.get_precision('Account'))


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'outsanding_supplier_local')
        cr.execute("""
            CREATE OR REPLACE VIEW outsanding_supplier_local AS (
            SELECT
                        min(fact.id) as id,
                        'Local'::character varying  as type,
                        fact.partner_id as partner_id,
                        fact.date_invoice as date,
                        to_char(date_trunc('year',fact.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',fact.date_invoice), 'MM') as month,
                        to_char(date_trunc('day',fact.date_invoice), 'YYYY-MM-DD') as day,
                        sum(fact.cc_amount_total) as amount_oustanding
            FROM        account_invoice fact, res_partner rp1
            WHERE       fact.state='open'
            AND         fact.type='in_invoice'
            AND         fact.partner_id=rp1.id
            AND         rp1.country_id in (select rp.country_id from res_company rc ,res_partner rp
                                where rc.partner_id=rp.id and rc.id = fact.company_id)
            GROUP BY fact.date_invoice,fact.partner_id

               )
        """)

#oustanding supplier paiement local
class outsanding_supplier_paiement_local(models.Model):

    _name='outsanding.supplier.paiement.local'
    _description='Outsanding supplier local'
    _auto=False


    id=fields.Integer(string='id',readonly=True)
    type = fields.Char('Type', size=128, readonly=True)
    date=fields.Date(string='Date',readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    amount_paiement = fields.Float(string='Amount paiement',readonly=True,digits=dp.get_precision('Account'))




    def init(self, cr):
        tools.drop_view_if_exists(cr, 'outsanding_supplier_paiement_local')
        cr.execute("""
            CREATE OR REPLACE VIEW outsanding_supplier_paiement_local AS (
            SELECT
                        min(fact.id) as id,
                        'Local'::character varying  as type,
                        fact.partner_id as partner_id,
                        fact.date_invoice as date,
                        to_char(date_trunc('year',fact.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',fact.date_invoice), 'MM') as month,
                        to_char(date_trunc('day',fact.date_invoice), 'YYYY-MM-DD') as day,
                        COALESCE(sum(avl.amount),0) as amount_paiement
            From res_partner rp1, account_invoice fact
                LEFT OUTER JOIN account_move_line aml ON (fact.move_id=aml.move_id)
                LEFT OUTER JOIN account_voucher_line avl ON (avl.move_line_id=aml.id)
                LEFT OUTER JOIN account_voucher av ON (av.id=avl.voucher_id)
            WHERE       fact.state='open'
            AND         av.state in ('posted','confirmed')
            AND         fact.type='in_invoice'
            AND         fact.partner_id=rp1.id
            AND         rp1.country_id in (select rp.country_id from res_company rc ,res_partner rp
                                where rc.partner_id=rp.id and rc.id = fact.company_id)
            GROUP BY fact.date_invoice,fact.partner_id

               )
        """)


        #oustanding supplier paiement local
class report_outsanding_supplier_local(models.Model):

    _name='report.outsanding.supplier.local'
    _description='Report outsanding supplier local'
    _auto=False


    id=fields.Integer(string='id',readonly=True)
    type = fields.Char('Type', size=128, readonly=True)
    date=fields.Date(string='Date',readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    amount_paiement = fields.Float(string='Amount paiement',readonly=True,digits=dp.get_precision('Account'))
    amount_oustanding = fields.Float(string='Amount outsanding',readonly=True,digits=dp.get_precision('Account'))
    amount_not_approved = fields.Float(string='Amount not approved',readonly=True,digits=dp.get_precision('Account'))
    amount_approved = fields.Float(string='Amount approved',readonly=True,digits=dp.get_precision('Account'))


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_outsanding_supplier_local')
        cr.execute("""
            CREATE OR REPLACE VIEW report_outsanding_supplier_local AS (
            SELECT
                   c.id as id,
                   c.date,
                   c.partner_id as partner_id,
                   c.year as year,
                   c.month as month,
                   c.day as day,
                   c.type as type,
                   0::float as amount_paiement,
                   0::float as amount_oustanding,
                   0::float as amount_not_approved,
                   c.amount_approved as amount_approved

            FROM

                   outsanding_supplier_approved_local c

            UNION

            SELECT
                   f.id as id,
                   f.date,
                   f.partner_id as partner_id,
                   f.year as year,
                   f.month as month,
                   f.day as day,
                   f.type as type,
                   0::float as amount_paiement,
                   0::float as amount_oustanding,
                   f.amount_not_approved as amount_not_approved,
                   0::float as amount_approved

            FROM

                   outsanding_supplier_not_approved_local f
            UNION

            SELECT
                   g.id as id,
                   g.date,
                   g.partner_id as partner_id,
                   g.year as year,
                   g.month as month,
                   g.day as day,
                   g.type as type,
                   0::float as amount_paiement,
                   g.amount_oustanding as amount_oustanding,
                   0::float as amount_not_approved,
                   0::float as amount_approved

            FROM

                   outsanding_supplier_local g
            UNION

            SELECT
                   a.id as id,
                   a.date,
                   a.partner_id as partner_id,
                   a.year as year,
                   a.month as month,
                   a.day as day,
                   a.type as type,
                   a.amount_paiement as amount_paiement,
                   0::float as amount_oustanding,
                   0::float as amount_not_approved,
                   0::float as amount_approved

            FROM

                   outsanding_supplier_paiement_local a


               )
        """)





    #oustanding supplier aproved external
class outsanding_supplier_approved_external(models.Model):

    _name='outsanding.supplier.approved.external'
    _description=' outsanding supplier external'
    _auto=False


    id=fields.Integer(string='id',readonly=True)
    type = fields.Char('Type', size=128, readonly=True)
    date=fields.Date(string='Date',readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    amount_approved = fields.Float(string='Amount approved',readonly=True,digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'outsanding_supplier_approved_external')
        cr.execute("""
            CREATE OR REPLACE VIEW outsanding_supplier_approved_external AS (
            SELECT
                        min(fact.id) as id,
                        'Local'::character varying  as type,
                        fact.partner_id as partner_id,
                        fact.date_invoice as date,
                        to_char(date_trunc('year',fact.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',fact.date_invoice), 'MM') as month,
                        to_char(date_trunc('day',fact.date_invoice), 'YYYY-MM-DD') as day,
                        sum(fact.cc_amount_total) as amount_approved
            FROM        account_invoice fact, res_partner rp1
            WHERE       fact.state='open'
            AND         fact.type='in_invoice'
            AND         fact.partner_id=rp1.id
            AND         rp1.country_id not in (select rp.country_id from res_company rc ,res_partner rp
                                where rc.partner_id=rp.id and rc.id = fact.company_id)
            AND         fact.id in (select inv_slip.invoice_id from invoice_slip_rel inv_slip, invoice_slip ins
                                    where ins.id=inv_slip.invoice_slip_id and ins.state='approved')
            GROUP BY fact.date_invoice,fact.partner_id

               )
        """)




#oustanding supplier aproved external
class outsanding_supplier_not_approved_external(models.Model):

    _name='outsanding.supplier.not.approved.external'
    _description=' outsanding supplier external'
    _auto=False


    id=fields.Integer(string='id',readonly=True)
    type = fields.Char('Type', size=128, readonly=True)
    date=fields.Date(string='Date',readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    amount_not_approved = fields.Float(string='Amount not approved',readonly=True,digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'outsanding_supplier_not_approved_external')
        cr.execute("""
            CREATE OR REPLACE VIEW outsanding_supplier_not_approved_external AS (
            SELECT
                        min(fact.id) as id,
                        'Local'::character varying  as type,
                        fact.partner_id as partner_id,
                        fact.date_invoice as date,
                        to_char(date_trunc('year',fact.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',fact.date_invoice), 'MM') as month,
                        to_char(date_trunc('day',fact.date_invoice), 'YYYY-MM-DD') as day,
                        sum(fact.cc_amount_total) as amount_not_approved
            FROM        account_invoice fact, res_partner rp1
            WHERE       fact.state='open'
            AND         fact.type='in_invoice'
            AND         fact.partner_id=rp1.id
            AND         rp1.country_id not in (select rp.country_id from res_company rc ,res_partner rp
                                where rc.partner_id=rp.id and rc.id = fact.company_id)
            AND         fact.id not in (select inv_slip.invoice_id from invoice_slip_rel inv_slip, invoice_slip ins
                                    where ins.id=inv_slip.invoice_slip_id and ins.state='approved')
            GROUP BY fact.date_invoice,fact.partner_id

               )
        """)


#oustanding supplier  external
class outsanding_supplier_external(models.Model):

    _name='outsanding.supplier.external'
    _description='outsanding supplier external'
    _auto=False


    id=fields.Integer(string='id',readonly=True)
    type = fields.Char('Type', size=128, readonly=True)
    date=fields.Date(string='Date',readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    amount_oustanding = fields.Float(string='Amount outsanding',readonly=True,digits=dp.get_precision('Account'))


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'outsanding_supplier_external')
        cr.execute("""
            CREATE OR REPLACE VIEW outsanding_supplier_external AS (
            SELECT
                        min(fact.id) as id,
                        'Local'::character varying  as type,
                        fact.partner_id as partner_id,
                        fact.date_invoice as date,
                        to_char(date_trunc('year',fact.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',fact.date_invoice), 'MM') as month,
                        to_char(date_trunc('day',fact.date_invoice), 'YYYY-MM-DD') as day,
                        sum(fact.cc_amount_total) as amount_oustanding
            FROM        account_invoice fact, res_partner rp1
            WHERE       fact.state='open'
            AND         fact.type='in_invoice'
            AND         fact.partner_id=rp1.id
            AND         rp1.country_id not in (select rp.country_id from res_company rc ,res_partner rp
                                where rc.partner_id=rp.id and rc.id = fact.company_id)
            GROUP BY fact.date_invoice,fact.partner_id

               )
        """)

#oustanding supplier paiement external
class outsanding_supplier_paiement_external(models.Model):

    _name='outsanding.supplier.paiement.external'
    _description='Outsanding supplier external'
    _auto=False


    id=fields.Integer(string='id',readonly=True)
    type = fields.Char('Type', size=128, readonly=True)
    date=fields.Date(string='Date',readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    amount_paiement = fields.Float(string='Amount paiement',readonly=True,digits=dp.get_precision('Account'))




    def init(self, cr):
        tools.drop_view_if_exists(cr, 'outsanding_supplier_paiement_external')
        cr.execute("""
            CREATE OR REPLACE VIEW outsanding_supplier_paiement_external AS (
            SELECT
                        min(fact.id) as id,
                        'Local'::character varying  as type,
                        fact.partner_id as partner_id,
                        fact.date_invoice as date,
                        to_char(date_trunc('year',fact.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',fact.date_invoice), 'MM') as month,
                        to_char(date_trunc('day',fact.date_invoice), 'YYYY-MM-DD') as day,
                        COALESCE(sum(avl.amount),0) as amount_paiement
            From res_partner rp1, account_invoice fact
                LEFT OUTER JOIN account_move_line aml ON (fact.move_id=aml.move_id)
                LEFT OUTER JOIN account_voucher_line avl ON (avl.move_line_id=aml.id)
                LEFT OUTER JOIN account_voucher av ON (av.id=avl.voucher_id)
            WHERE       fact.state='open'
            AND         av.state in ('posted','confirmed')
            AND         fact.type='in_invoice'
            AND         fact.partner_id=rp1.id
            AND         rp1.country_id not in (select rp.country_id from res_company rc ,res_partner rp
                                where rc.partner_id=rp.id and rc.id = fact.company_id)
            GROUP BY fact.date_invoice,fact.partner_id

               )
        """)


        #oustanding supplier paiement external
class report_outsanding_supplier_external(models.Model):

    _name='report.outsanding.supplier.external'
    _description='Report outsanding supplier external'
    _auto=False


    id=fields.Integer(string='id',readonly=True)
    type = fields.Char('Type', size=128, readonly=True)
    date=fields.Date(string='Date',readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    amount_paiement = fields.Float(string='Amount paiement',readonly=True,digits=dp.get_precision('Account'))
    amount_oustanding = fields.Float(string='Amount outsanding',readonly=True,digits=dp.get_precision('Account'))
    amount_not_approved = fields.Float(string='Amount not approved',readonly=True,digits=dp.get_precision('Account'))
    amount_approved = fields.Float(string='Amount approved',readonly=True,digits=dp.get_precision('Account'))


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_outsanding_supplier_external')
        cr.execute("""
            CREATE OR REPLACE VIEW report_outsanding_supplier_external AS (
            SELECT
                   c.id as id,
                   c.date,
                   c.partner_id as partner_id,
                   c.year as year,
                   c.month as month,
                   c.day as day,
                   c.type as type,
                   0::float as amount_paiement,
                   0::float as amount_oustanding,
                   0::float as amount_not_approved,
                   c.amount_approved as amount_approved

            FROM

                   outsanding_supplier_approved_external c

            UNION

            SELECT
                   f.id as id,
                   f.date,
                   f.partner_id as partner_id,
                   f.year as year,
                   f.month as month,
                   f.day as day,
                   f.type as type,
                   0::float as amount_paiement,
                   0::float as amount_oustanding,
                   f.amount_not_approved as amount_not_approved,
                   0::float as amount_approved

            FROM

                   outsanding_supplier_not_approved_external f
            UNION

            SELECT
                   g.id as id,
                   g.date,
                   g.partner_id as partner_id,
                   g.year as year,
                   g.month as month,
                   g.day as day,
                   g.type as type,
                   0::float as amount_paiement,
                   g.amount_oustanding as amount_oustanding,
                   0::float as amount_not_approved,
                   0::float as amount_approved

            FROM

                   outsanding_supplier_external g
            UNION

            SELECT
                   a.id as id,
                   a.date,
                   a.partner_id as partner_id,
                   a.year as year,
                   a.month as month,
                   a.day as day,
                   a.type as type,
                   a.amount_paiement as amount_paiement,
                   0::float as amount_oustanding,
                   0::float as amount_not_approved,
                   0::float as amount_approved

            FROM

                   outsanding_supplier_paiement_external a


               )
        """)




	
	
