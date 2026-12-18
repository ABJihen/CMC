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
from __future__ import division
from datetime import datetime
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp


class invoice_paiement_confirmed(models.Model):

    _name = "invoice.paiement.confirmed"
    _auto = False
    _description = "INVOICE PAIEMENT CONFIRMED "



    id =  fields.Integer('id', readonly=True)
    number =  fields.Char('number', readonly=True)
    cc_amount_total = fields.Float('Total dinars', readonly=True, digits=dp.get_precision('Account'))
    total_confirmed = fields.Float('total confirmed ', readonly=True, digits=dp.get_precision('Account'))


    def init(self, cr):

        """
            CRM Lead Report
            @param cr: the current row, from the database cursor
        """
        tools.drop_view_if_exists(cr, 'invoice_paiement_confirmed')
        cr.execute("""
            CREATE OR REPLACE VIEW invoice_paiement_confirmed AS (
            select i.id as id,
                i.number as number,
                i.cc_amount_total as cc_amount_total,
                COALESCE(sum(avl.amount),0) as total_confirmed
                From account_invoice i
                LEFT OUTER JOIN account_move_line aml ON (i.move_id=aml.move_id)
                LEFT OUTER JOIN account_voucher_line avl ON (avl.move_line_id=aml.id)
                LEFT OUTER JOIN account_voucher av ON (av.id=avl.voucher_id)
                LEFT OUTER JOIN account_journal aj ON (aj.id=av.journal_id)

                WHERE i.type in ('out_invoice') and i.state in ('open','paid')
                and av.type='receipt' and av.state in ('confirmed')
                and (aj.name like 'CHEQ%')
                group by
                i.id

            )""")


# key: Taux de réglement des factures du mois en cours

class report_invoice_paid_current_month(models.Model):
    _name = "report.invoice.paid.current.month"
    _description = "Invoice Paid Current Month"
    _auto = False
    
   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    total_invoice = fields.Float('Taux Invoice',readonly=True)
    designation = fields.Char('Designation')
        
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_invoice_paid_current_month')
        cr.execute("""
            CREATE OR REPLACE view report_invoice_paid_current_month AS (
                
                SELECT
                       min(i.id) as id,
                       (sum(i.cc_amount_total)*100 / sum(i.cc_amount_total)) as total_invoice,
                       'Factures'::character varying as designation,
                       to_char(date_trunc('day',current_date), 'MM') as month
                FROM
                        account_invoice i
                WHERE
                      i.type in('out_invoice')
                      and i.state in ('open','paid')
                      and (select extract( 'month' from date_invoice)) = (select extract('month' from current_date))
                      and (select extract( 'year' from date_invoice)) = (select extract('year' from current_date))

                UNION

                SELECT
                       max(i.id) as id,
                       ((sum((i.residual*i.sale_rate)+ COALESCE((select i1.total_confirmed from invoice_paiement_confirmed i1 where i1.id=i.id),0) ))*100 / sum(i.cc_amount_total)) as total_invoice,
                       'Reglements'::character varying as designation,
                       to_char(date_trunc('day',current_date), 'MM') as month
                FROM
                        account_invoice i
                WHERE
                      i.type in('out_invoice')
                      and i.state in ('open','paid')
                      and (select extract( 'month' from date_invoice)) = (select extract('month' from current_date))
                      and (select extract( 'year' from date_invoice)) = (select extract('year' from current_date))
               )
        """)


	
	
class report_customer_blocked(models.Model):
    _name = "report.customer.blocked"
    _description = "Report customer blocked"
    _auto = False
    
   
    id= fields.Integer('id')
    taux = fields.Float('Taux',readonly=True,digits=dp.get_precision('Account'))
    designation = fields.Char('Designation')
        
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_customer_blocked')
        cr.execute("""
            CREATE OR REPLACE view report_customer_blocked AS (
                
                SELECT
                       min(p.id) as id,
                       (count(p.id)*100 / count(p.id)):: decimal(16,3) as taux,
                       'Client'::character varying as designation
                FROM
                       res_partner p
                WHERE p.customer='TRUE' and p.active='TRUE'
       
                
                UNION
                
                SELECT
                       max(p1.id) as id,
                       (count(p1.id)*100 / (select count(p.id) from res_partner p WHERE p.customer='TRUE' and p.active='TRUE')):: decimal(16,3) as taux,
                       'Client bloque'::character varying as designation
                FROM
                       res_partner p1
       
                WHERE
                       p1.customer='TRUE' and p1.blocked='TRUE' and p1.active='TRUE'
                
               )
        """)	


# key: Taux des clients inactifs par periode

class report_customer_inactive(models.Model):
    _name = "report.customer.inactive"
    _description = "Report Customer Inactive"
    _auto = False
    
    @api.one
    def _get_rate(self):
        date_from = self._context.get('from_date')
        self.date_from = date_from
        date_to = self._context.get('to_date')
        self.date_to = date_to

        self._cr.execute("select count(distinct(s.partner_id)) FROM sale_order s WHERE s.state in ('done','progress') and s.date_order>= %s and s.date_order <= %s ", (date_from,date_to )),
        res = self._cr.fetchone()[0]
        self._cr.execute("select count(r.id) FROM res_partner r WHERE r.customer=true and r.active=true "),
        total_customer = self._cr.fetchone()[0]
        x=((total_customer- res )/ total_customer)
        self.rate = round(x, 3)


    id= fields.Integer('id')
    total_customer = fields.Integer('total_customer',readonly=True)
    rate = fields.Float('Rate', compute='_get_rate', multi='_get_rate')
    date_from = fields.Date('Date from', compute='_get_rate', multi='_get_rate')
    date_to = fields.Date('Date to', compute='_get_rate', multi='_get_rate')


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_customer_inactive')
        cr.execute("""
            CREATE OR REPLACE view report_customer_inactive AS (
                
                SELECT max(r.id) as id, count(r.id) as total_customer FROM res_partner r WHERE r.customer=true and r.active=true

                  )
        """)
	
	

# key: Total imapye sut total regelemnt

class report_total_paiement(models.Model):
    _name = "report.total.paiement"
    _description = "Report Total Paiement"
    _auto = False
    
   
    id= fields.Integer('id')
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    amount = fields.Float('Nombre',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)    
    name = fields.Char('Name',  readonly=True)   
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_total_paiement')
        cr.execute("""
            CREATE OR REPLACE view report_total_paiement AS (
                
                SELECT
                 
                      min(v.id) as id,
                      sum(v.amount) as amount,
                      to_char(date_trunc('day',v.date), 'MM') as month,
                      to_char(date_trunc('day',v.date), 'YYYY') as year,
                      'Reglement'::character varying as name
                      
                FROM  
                     account_voucher v
                WHERE
                    v.state not in ('draft','replaced','returned')
                    and v.type='receipt'
                    group by month ,year

               )
        """)




class report_total_unpaid(models.Model):
    _name = "report.total.unpaid"
    _description = "Report Total Unpaid"
    _auto = False
    
   
    id= fields.Integer('id')
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    amount = fields.Float('Nombre',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)    
    name = fields.Char('Name',  readonly=True)   
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_total_unpaid')
        cr.execute("""
            CREATE OR REPLACE view report_total_unpaid AS (
                
                SELECT
                 
                      max(v.id) as id,
                      sum(v.amount) as amount,
                      to_char(date_trunc('day',v.date), 'MM') as month,
                      to_char(date_trunc('day',v.date), 'YYYY') as year,
                      'Impayer'::character varying as name
                      
                FROM  
                     account_voucher v
                WHERE
                    v.state = 'unpaid'
                    and v.type='receipt'
                    group by month ,year

               )
        """)



class report_taux_unpaid(models.Model):
    _name = "report.taux.unpaid"
    _description = "Report Taux Unpaid"
    _auto = False
    
   
    id= fields.Integer('id')
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    taux_unpaid = fields.Float('Taux',readonly=True,digits=dp.get_precision('Account'))
    year = fields.Char('Year', size=4, readonly=True)    
    name = fields.Char('Name',  readonly=True)   
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_taux_unpaid')
        cr.execute("""
            CREATE OR REPLACE view report_taux_unpaid AS (
                
                SELECT
                 
                      p.id as id,
                      (p.amount*100/v.amount):: decimal(16,3) as taux_unpaid,
                      p.month as month,
                      p.year as year,
                      'Impayer'::character varying as name
                      
                FROM  
                     report_total_unpaid p,report_total_paiement v
                WHERE
                  v.month=p.month
                  and v.year=p.year
                  
                  
                    

               )
        """)


 
