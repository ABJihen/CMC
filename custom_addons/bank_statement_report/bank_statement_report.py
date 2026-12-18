# -*- coding: utf-8 -*-
"""Classes and definitions used in parsing bank statements."""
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

from openerp import models,tools, fields, api
from openerp.osv import osv
from openerp.tools.translate import _
from openerp.exceptions import except_orm, Warning, RedirectWarning
import openerp.addons.decimal_precision as dp
import time




    
class res_partner_bank(models.Model):
    _inherit = "res.partner.bank"
    _order = "id desc"
    


    @api.one
    def _get_real_solde(self):
        if self.journal_id:
            query="Select balance_end_real from account_bank_statement where journal_id=%s and state='confirm' order by date DESC"
            self._cr.execute(query,(self.journal_id.id,))
            bank_statement=self._cr.fetchone()
            if bank_statement:
                self.real_solde=bank_statement[0]
      
    @api.one
    def _get_bank_solde(self):
        if self.journal_id:
            self.bank_solde=self.journal_id.default_credit_account_id.balance

    @api.one
    def _get_versement(self):
        total=0.0
        payement_slip=self.env['payment.slip'].search([('state','=','versed'),('res_partner_bank_id','=',self.id)])
        account_voucher=self.env['account.voucher'].search(['&',('payment_slip_ids','in',payement_slip.ids),'|',('state','=','confirmed'),'&','&',
                                                            ('state','=','posted'),('state_bill','=',False),('journal_id.name','like','TRAIT')])
        for av in account_voucher:
            total=total+av.amount
        self.versement=total

    @api.one
    def _get_payment(self):
        total=0.0
        chech_transmit=self.env['bank.check.transmit'].search([('state','in',('draft','paid')),('type','=','supplier'),('voucher_ids','=',False),('ccb_number','=',self.id)])
        for check in chech_transmit:
            total=check.check_amount+total
        vouchers=self.env['account.voucher'].search([('bank_check_transmit_id.ccb_number','=',self.id),('state','in',('draft','confirmed'))])
        for av in vouchers:
            total=total+av.amount
        self.payment=total

    @api.one
    def _get_day(self):
        return 500
      
    @api.one
    def _get_week_one(self):
        return 500  
      
      
    @api.one
    def _get_week_two(self):
        return 500
      
      
    @api.one
    def _get_engagement(self):
        return 500
      
    @api.one
    def _get_debt(self):
        return 500
      
    @api.one
    def _get_eng_month(self):
        return 500
      
      
    @api.one
    def _get_debt_month(self):
        return 500
      
    @api.one
    def _get_debt_expired(self):
        return 500
      



    autorisation = fields.Float(string='Autorisation',digits=dp.get_precision('Account'))
    real_solde = fields.Float(compute='_get_real_solde', string='Real Solde', digits=dp.get_precision('Account'), store=False)
    bank_solde = fields.Float(compute='_get_bank_solde', string='Bank Solde', digits=dp.get_precision('Account'), store=False)
    versement= fields.Float(compute='_get_versement', string='Instaces Versement', digits=dp.get_precision('Account'), store=False)
    payment = fields.Float(compute='_get_payment', string='Instances Paiement', digits=dp.get_precision('Account'), store=False)
    day = fields.Float(compute='_get_day', string='day', digits=dp.get_precision('Account'),store=False)
    week_one = fields.Float(compute='_get_week_one', string='Week 1', digits=dp.get_precision('Account'), store=False)
    week_two = fields.Float(compute='_get_week_two', string='Week 2', digits=dp.get_precision('Account'), store=False)
    engagement = fields.Float(compute='_get_engagement', string='Engagement Month', digits=dp.get_precision('Account'), store=False)
    debt = fields.Float(compute='_get_debt', string='Creances Partners', digits=dp.get_precision('Account'), store=False)
    eng_month = fields.Float(compute='_get_eng_month', string='Eng Month+1', digits=dp.get_precision('Account'), store=False)
    debt_month = fields.Float(compute='_get_debt_month', string='Creances Partners Month +1', digits=dp.get_precision('Account'), store=False)
    debt_expired = fields.Float(compute='_get_debt_expired', string='Creances Expired', digits=dp.get_precision('Account'), store=False)



    bill_cashing_local = fields.Float('Bill cashing local')
    bill_cashing_external = fields.Float('Bill cashing exernal')
    bill_expect_local = fields.Float('Bill expect local')
    bill_expect_external = fields.Float('Bill expect exernal')
    bill_payment = fields.Float('Bill payment')
    bill_discount = fields.Float('Bill discount')
    check_account_keeping_fees = fields.Float('check account fees')
    current_account_keeping_fees = fields.Float('current account fees')
    saving_account_keeping_fees = fields.Float('saving account fees')
    check_caching_local = fields.Float('check caching local')
    check_cashing_external = fields.Float('check caching external')
    certified_check = fields.Float('certified check')
    check_not_fees_povision = fields.Float('check not fees provision')
    electronic_card = fields.Float('electronic card')
    local_card = fields.Float('local card')
    international_card = fields.Float('international card')
    transfer_issued_local = fields.Float('transfer issued local')
    transfer_issued_external = fields.Float('transfer issued external')
    transfer_received_local = fields.Float('transfer received local')
    transfer_received_external = fields.Float('transfer received external')
    reglement_succession_resident = fields.Float('reglement succession resident')
    reglement_succession_not_resident = fields.Float('reglement succession not resident')
    research_account_partner = fields.Float('research_account_partner')
    transfer_interbanq_telecompense= fields.Float('transfer_interbanq_telecompense')
    support_electronique= fields.Float('support_electronique')
    support_papier= fields.Float('support_papier')
    avis_cheque_not_povision = fields.Float('avis_cheque_not_povision')
    reconstitution_cheque_not_povision= fields.Float('reconstitution_cheque_not_povision')
    mise_opposition_cheque= fields.Float('mise_opposition_cheque')
    delivrance_effet= fields.Float('delivrance_effet')
    effet_hors_place= fields.Float('effet_hors_place')
    effet_place= fields.Float('effet_place')
    mise_opposition_effet= fields.Float('mise_opposition_effet')
    autre= fields.Float('autre')
    recuperation_effet_impayed= fields.Float('recuperation_effet_impayed')
    internet_banking= fields.Float('internet_banking')
    title_importation_exportation= fields.Float('title_importation_exportation')
    information_investissement= fields.Float('information_investissement')
    caution_not_bloked_provision= fields.Float('caution_not_bloked_provision')
    caution_bloked_provision= fields.Float('caution_bloked_provision')
    prelevement_emis= fields.Float('prelevement_emis')
    prelevement_received= fields.Float('prelevement_received')
    open_commission_bloked_provision= fields.Float('open_commission_bloked_provision')
    open_commission_not_bloked_provision= fields.Float('open_commission_not_bloked_provision')
    update_commission_bloked_provision= fields.Float('update_commission_bloked_provision')
    update_commission_not_bloked_provision= fields.Float('update_commission_not_bloked_provision')
    update_amount= fields.Float('update_amount')
    update_autre= fields.Float('update_autre')
    commision_engagement= fields.Float('commision_engagement')
    commission_realisation= fields.Float('commission_realisation')
    commision_transmission_doc= fields.Float('commision_transmission_doc')
    commission_confirmed= fields.Float('commission_confirmed')
    amount_doc_export= fields.Float('amount_doc_export')
    update_doc_export= fields.Float('update_doc_export')
    commission_realisation_doc_export= fields.Float('commission_realisation_doc_export')
    commission_notification_doc_export= fields.Float('commission_notification_doc_export')
    commission_leve_doc_export= fields.Float('commission_leve_doc_export')
    commission_payment= fields.Float('commission_payment')
    commission_acceptation_doc_import= fields.Float('commission_acceptation_doc_import')
    commission_realisation_doc_import= fields.Float('commission_realisation_doc_import')
    commission_endos= fields.Float('commission_endos')
    commission_change_realisation_doc_export= fields.Float('commission_change_realisation_doc_export')
    commission_acceptation_encaissement_doc_export= fields.Float('commission_acceptation_encaissement_doc_export')
    commission_encaissement_check_devise_local= fields.Float('commission_encaissement_check_devise_local')
    commission_encaissement_check_devise_external= fields.Float('commission_encaissement_check_devise_external')
    reglement_tnd= fields.Float('reglement_tnd')
    reglement_devise= fields.Float('reglement_devise')
    virement_emis= fields.Float('virement_emis')
  
# report paiement supplier per period and bank:echancier mensuel des engagement par periode et par banque etat instances

class report_payment_supplier(models.Model):

    _name = 'report.payment.supplier'
    _description='Report'
    _auto=False
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date due',readonly=True)
    amount = fields.Float(string='total',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    virement = fields.Char(string='Bank',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_payment_supplier')
        cr.execute("""
            CREATE OR REPLACE VIEW report_payment_supplier AS (      
            SELECT
                        CAST (('1' || min(i.id)) AS INTEGER) as id,
                        sum(i.cc_amount_total) as amount,
                        'Virement locaux' as virement,
                        i.date_due as date,
                        to_char(date_trunc('year',i.date_due), 'YYYY') as year,
                        to_char(date_trunc('month',i.date_due), 'MM') as month,
                        to_char(date_trunc('day',i.date_due), 'YYYY-MM-DD') as day
                        from account_invoice i, res_partner p,res_country c
            WHERE      
                        i.type='in_invoice' 
                        and i.state = 'open'
                        and i.id not in (select invoice_id from invoice_credit_letter_rel)
                        and i.partner_id=p.id
                        and p.country_id=c.id
                        and c.id in ( select res_country.id from res_company ,res_country,res_partner 
                                      where res_company.partner_id=res_partner.id
                                      and res_partner.country_id=res_country.id)  
                        group by i.date_due

            UNION
                   
            SELECT    
                        CAST (('2' || min(i.id)) AS INTEGER) as id,
                        sum(i.cc_amount_total) as amount , 
                        'Virement locaux' as virement,
                        i.date_due as date,
                        to_char(date_trunc('year',i.date_due), 'YYYY') as year,
                        to_char(date_trunc('month',i.date_due), 'MM') as month,
                        to_char(date_trunc('day',i.date_due), 'YYYY-MM-DD') as day
                        from invoice_credit_letter_rel r,account_invoice i ,credit_letter l,res_partner p,res_country c

            WHERE 
                        i.id=r.invoice_id
                        and l.id=r.credit_letter_id
                        and i.partner_id=p.id
                        and p.country_id=c.id
                        and c.id in ( select res_country.id from res_company ,res_country,res_partner 
                                      where res_company.partner_id=res_partner.id
                                      and res_partner.country_id=res_country.id)  
                        
                        group by i.date_due
                        
            UNION
                   
            SELECT
                        CAST (('3' || min(i.id)) AS INTEGER) as id,
                        sum(i.cc_amount_total) as amount,
                        'Virement Etrangers' as virement,
                        i.date_due as date,
                        to_char(date_trunc('year',i.date_due), 'YYYY') as year,
                        to_char(date_trunc('month',i.date_due), 'MM') as month,
                        to_char(date_trunc('day',i.date_due), 'YYYY-MM-DD') as day
                        from account_invoice i, res_partner p,res_country c
            WHERE      
                        i.type='in_invoice' 
                        and i.state = 'open'
                        and i.id not in (select invoice_id from invoice_credit_letter_rel)
                        and i.partner_id=p.id
                        and p.country_id=c.id
                        and c.id not in ( select res_country.id from res_company ,res_country,res_partner 
                                      where res_company.partner_id=res_partner.id
                                      and res_partner.country_id=res_country.id)  
                        group by i.date_due

            UNION
                   
            SELECT    
                        CAST (('4' || min(i.id)) AS INTEGER) as id,
                        sum(i.cc_amount_total) as amount , 
                        'Virement Etrangers' as virement,
                        i.date_due as date,
                        to_char(date_trunc('year',i.date_due), 'YYYY') as year,
                        to_char(date_trunc('month',i.date_due), 'MM') as month,
                        to_char(date_trunc('day',i.date_due), 'YYYY-MM-DD') as day
                        from invoice_credit_letter_rel r,account_invoice i ,credit_letter l,res_partner p,res_country c

            WHERE 
                        i.id=r.invoice_id
                        and l.id=r.credit_letter_id
                        and i.partner_id=p.id
                        and p.country_id=c.id
                        and c.id not in ( select res_country.id from res_company ,res_country,res_partner 
                                      where res_company.partner_id=res_partner.id
                                      and res_partner.country_id=res_country.id)  
                        
                        group by i.date_due           
                      
               )
        """)   
	


class monthly_schedule_payment_supplier_instance(models.Model):

    _name = 'monthly.schedule.payment.supplier.instance'
    _description='Report'
    _auto=False
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date due',readonly=True)
    amount = fields.Float(string='total',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    virement = fields.Char(string='Virement',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'monthly_schedule_payment_supplier_instance')
        cr.execute("""
            CREATE OR REPLACE VIEW monthly_schedule_payment_supplier_instance AS (      
            SELECT
                  min(p.id) as id,
                  p.date as date,
                  sum(p.amount) as amount,
                  p.year as year,
                  p.month as month,
                  p.day as day,
                  p.virement as virement
            FROM
                 report_payment_supplier p
            
           GROUP BY
               p.date,p.year,p.day,p.month,p.virement
                      
               )
        """)   	


	
class monthly_schedule_payment_supplier(models.Model):

    _name = 'monthly.schedule.payment.supplier'
    _description='Report'
    _auto=False
    
    id=fields.Integer(string='id',readonly=True)
    date=fields.Date(string='Date due',readonly=True)
    amount = fields.Float(string='total',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    bank = fields.Char(string='Bank',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'monthly_schedule_payment_supplier')
        cr.execute("""
            CREATE OR REPLACE VIEW monthly_schedule_payment_supplier AS (      
            SELECT
                  min(v.id) as id,
                  v.date as date,
                  sum(v.amount) as amount,
                  to_char(date_trunc('year',v.date), 'YYYY') as year,
                  to_char(date_trunc('month',v.date), 'MM') as month,
                  to_char(date_trunc('day',v.date), 'YYYY-MM-DD') as day,
                  b.name as bank
            FROM
                 account_voucher v,res_bank b
                 
            WHERE 
                 v.bank_transmitter=b.id
                 and v.type='payment'
                 and v.state='posted'
            
           GROUP BY
               v.date,b.name
                      
               )
        """)   	


