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

from datetime import datetime
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp


# key: Evolution CA

class report_evolution_turnover_n(models.Model):
    _name = "report.evolution.turnover.n"
    _description = "Turnover Evolution N"
    _auto = False
    
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_turnover = fields.Float('Company Currency Turnover',readonly=True)
    designation = fields.Char('Designation', readonly=True)    
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_evolution_turnover_n')
        cr.execute("""
            CREATE OR REPLACE view report_evolution_turnover_n AS (
                SELECT
                        min(i.id) as id,
                        to_char(date_trunc('day',i.date), 'MM') as month,
		        (sum(i.cc_amount_total))::decimal(16,3) as cc_turnover,
                        (select extract('year' from current_date)) as designation
                    FROM 
                        report_invoice_refund i                          
                    WHERE 
                       (select extract('year' from i.date)) = (select extract('year' from current_date))
                    GROUP BY                        
                        to_char(date_trunc('day',i.date), 'MM')

               )
        """)

class report_evolution_turnover_n_1(models.Model):
    _name = "report.evolution.turnover.n.1"
    _description = "Turnover Evolution N-1"
    _auto = False

    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_turnover = fields.Float('Company Currency Turnover', digits=dp.get_precision('Account'), readonly=True)
    designation = fields.Char('Designation', readonly=True)    
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_evolution_turnover_n_1')
        cr.execute("""
            CREATE OR REPLACE view report_evolution_turnover_n_1 AS (
                SELECT
                        min(i.id) as id,
                        to_char(date_trunc('day',i.date), 'MM') as month,
		        (sum(i.cc_amount_total))::decimal(16,3) as cc_turnover,
                        (select extract('year' from current_date)-1) as designation
                    FROM 
                        report_invoice_refund i                          
                    WHERE 
                       (select extract('year' from i.date)) = (select extract('year' from current_date)-1)
                    GROUP BY                        
                        to_char(date_trunc('day',i.date), 'MM')

               )
        """)
class report_evolution_turnover_n_2(models.Model):
    _name = "report.evolution.turnover.n.2"
    _description = "Turnover Evolution N-2"
    _auto = False

    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_turnover = fields.Float('Company Currency Turnover', digits=dp.get_precision('Account'), readonly=True)
    designation = fields.Char('Designation', readonly=True)    
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_evolution_turnover_n_2')
        cr.execute("""
            CREATE OR REPLACE view report_evolution_turnover_n_2 AS (
                SELECT
                        min(i.id) as id,
                        to_char(date_trunc('day',i.date), 'MM') as month,
		        (sum(i.cc_amount_total))::decimal(16,3) as cc_turnover,
                        (select extract('year' from current_date)-2) as designation
                    FROM 
                        report_invoice_refund i                          
                    WHERE 
                       (select extract('year' from i.date)) = (select extract('year' from current_date)-2)
                    GROUP BY                        
                         to_char(date_trunc('day',i.date), 'MM')

               )
        """)          
class report_evolution_turnover(models.Model):
    _name = "report.evolution.turnover"
    _description = "Turnover Evolution"
    _auto = False

    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    designation = fields.Char('Designation', readonly=True)    
    cc_turnover = fields.Float('Company Currency Turnover', digits=dp.get_precision('Account'), readonly=True)
        
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_evolution_turnover')
        cr.execute("""
            CREATE OR REPLACE view report_evolution_turnover AS (
                 SELECT
                        CAST (('1' || i.id) AS INTEGER) as id,
                        i.month as month,
                        ((i.cc_turnover - (select g.cc_turnover from report_evolution_turnover_n_1 g where i.month = g.month)) / (select c.cc_turnover from report_evolution_turnover_n_1 c where i.month = c.month))::decimal(16,3) as cc_turnover,
                        i.designation as designation
                    FROM 
                        report_evolution_turnover_n i

             UNION
                 SELECT
                        CAST (('2' || r.id) AS INTEGER) as id,
                        r.month as month,
                        ((r.cc_turnover - (select d.cc_turnover from report_evolution_turnover_n_2 d where r.month = d.month)) / (select v.cc_turnover from report_evolution_turnover_n_2 v where r.month = v.month))::decimal(16,3) as cc_turnover,
                        r.designation as designation
                    FROM 
                        report_evolution_turnover_n_1 r


               )
        """)

# key: Performance financiere

class report_total_encaissement(models.Model):
    _name = "report.total.encaissement"
    _description = "Total Encaissement"
    _auto = False
        
    cc_amount = fields.Float('Company Currency Amount', digits=dp.get_precision('Account'), readonly=True)
    year = fields.Integer('Year',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_total_encaissement')
        cr.execute("""
            CREATE OR REPLACE view report_total_encaissement AS (
                SELECT
                        min(v.id) as id,
                        sum(v.cc_amount) as cc_amount,
                        (select extract('year' from v.date)) as year
                    FROM 
                        account_voucher v                          
                    WHERE 
                        v.type = 'receipt'
                        and v.state in ('posted', 'confirmed')
                    GROUP BY
                        year

               )
        """)         
        
class report_total_decaissement(models.Model):
    _name = "report.total.decaissement"
    _description = "Total Decaissement"
    _auto = False
        
    cc_amount = fields.Float('Company Currency Amount', digits=(12,6), readonly=True)
    year = fields.Integer('Year',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_total_decaissement')
        cr.execute("""
            CREATE OR REPLACE view report_total_decaissement AS (
                SELECT
                        min(v.id) as id,
                        sum(v.cc_amount) as cc_amount,
                        (select extract('year' from v.date)) as year
                    FROM 
                        account_voucher v                          
                    WHERE 
                        v.type = 'payment'
                        and v.state in ('posted', 'confirmed')
                    GROUP BY
                        year    

               )
        """)         
        
        
class report_performance_financier(models.Model):
    _name = "report.performance.financier"
    _description = "Performance Financier"
    _auto = False
           
    ratio = fields.Float('Ratio', readonly=True)
    year = fields.Integer('Year',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_performance_financier')
        cr.execute("""
            CREATE OR REPLACE view report_performance_financier AS (
                 SELECT 
                          min(A.id) as id,
                          sum (A.cc_amount) as amount_en,
                          A.year as year,
                          sum (B.cc_amount) as amont_de,
                          round(((sum (A.cc_amount)/ sum(B.cc_amount))),3) as ratio
                     FROM report_total_encaissement A,
                          report_total_decaissement B
                     WHERE A.year = B.year
                     GROUP BY
                           A.year
                     

               )
        """) 

# key: Performance recouvrement

class total_recouvrement(models.Model):
    _name = "total.recouvrement"
    _description = "Total Recouvrement"
    _auto = False
        
    cc_amount = fields.Float('Company Currency Amount', digits=dp.get_precision('Account'), readonly=True)
    year = fields.Integer('Year',readonly=True)
    month = fields.Integer('Month',readonly=True) 
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'total_recouvrement')
        cr.execute("""
            CREATE OR REPLACE view total_recouvrement AS (
                SELECT
                        min(v.id) as id,
                        (sum(v.cc_amount))::decimal(16,3) as cc_amount,
                        (select extract('year' from v.date)) as year,
                        (select extract('month' from v.date)) as month
                    FROM 
                        account_voucher v                          
                    WHERE 
                        v.type = 'receipt'
                        and v.state in ('posted', 'confirmed')
                    GROUP BY
                        year,
                        month

               )
        """)      

class report_total_recouvrement(models.Model):
    _name = "report.total.recouvrement"
    _description = "Total Recouvrement"
    _auto = False
        
    taux = fields.Float('Taux', readonly=True)
    year = fields.Integer('Year',readonly=True)
    month = fields.Selection([(1,'January'), (2,'February'), (3,'March'), (4,'April'),(5,'May'), (6,'June'), (7,'July'), (8,'August'), (9,'September'),(10,'October'), (11,'November'), (12,'December'),], string='Month',readonly=True , select=True)    
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_total_recouvrement')
        cr.execute("""
            CREATE OR REPLACE view report_total_recouvrement AS (            
                    SELECT
                        min(v.id) as id,
                        v.year,
                        v.month,
                        round((v.cc_amount / ( CASE 
					    WHEN v.month = 1 THEN (select g.cc_amount 
								  from total_recouvrement g 
								  where v.year = (g.year+1)
								  and g.month = '12')
                                           ELSE (select g.cc_amount 
						from total_recouvrement g 
						where v.year = g.year 
						and v.month = (g.month+1))
                                            END)),3) as taux
                    FROM 
                        total_recouvrement v
                    GROUP BY
                        year,
                        month,
                        v.cc_amount
               )
        """)

# key: Taux des reglements par titre

class report_rate_payment_traite(models.Model):
    _name = "report.rate.payment.traite"
    _description = "Rate Payment Traite"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    designation = fields.Char('Type', readonly=True)
    taux = fields.Float('Taux', readonly=True, digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_payment_traite')
        cr.execute("""
            CREATE OR REPLACE view report_rate_payment_traite AS (
               SELECT
                        min(v.id) as id,
                        to_char(date_trunc('day',v.date), 'YYYY') as year,
                        to_char(date_trunc('day',v.date), 'MM') as month,
                        (sum (v.amount))::decimal(16,3) as taux,
                        'Traite'::character varying as designation
                    FROM 
                        account_voucher v,
                        account_journal j
                    WHERE
                        j.id = v.journal_id
                        and v.type = 'receipt' 
                        and v.state in ('posted', 'confirmed')
                        and j.name LIKE 'TRAITE%'
                    GROUP BY 
                         to_char(date_trunc('day',v.date), 'YYYY'),
                         to_char(date_trunc('day',v.date), 'MM')

               )
        """)  

class report_rate_payment_virement(models.Model):
    _name = "report.rate.payment.virement"
    _description = "Rate Payment Virement"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    designation = fields.Char('Type', readonly=True)
    taux = fields.Float('Taux', readonly=True, digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_payment_virement')
        cr.execute("""
            CREATE OR REPLACE view report_rate_payment_virement AS (
               SELECT
                        min(v.id) as id,
                        to_char(date_trunc('day',v.date), 'YYYY') as year,
                        to_char(date_trunc('day',v.date), 'MM') as month,
                        (sum (v.amount))::decimal(16,3) as taux,
                        'VIREMENT'::character varying as designation
                    FROM 
                        account_voucher v,
                        account_journal j
                    WHERE
                        j.id = v.journal_id
                        and v.type = 'receipt' 
                        and v.state in ('posted', 'confirmed')
                        and j.name NOT LIKE 'TRAITE%'
                        and j.name NOT LIKE 'CHEQUE%'
                        and j.name != 'RETENU A LA SOURCE' 
                        and j.type = 'bank'
                    GROUP BY 
                        to_char(date_trunc('day',v.date), 'YYYY'),
                        to_char(date_trunc('day',v.date), 'MM')

               )
        """)  
 
class report_rate_payment_caisse(models.Model):
    _name = "report.rate.payment.caisse"
    _description = "Rate Payment caisse"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    designation = fields.Char('Type', readonly=True)
    taux = fields.Float('Taux', readonly=True, digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_payment_caisse')
        cr.execute("""
            CREATE OR REPLACE view report_rate_payment_caisse AS (
               SELECT
                        min(v.id) as id,
                        to_char(date_trunc('day',v.date), 'YYYY') as year,
                        to_char(date_trunc('day',v.date), 'MM') as month,
                        (sum (v.amount))::decimal(16,3) as taux,
                        'CAISSE'::character varying as designation
                    FROM 
                        account_voucher v,
                        account_journal j
                    WHERE
                        j.id = v.journal_id
                        and v.type = 'receipt' 
                        and v.state in ('posted', 'confirmed')
                        and j.type = 'cash'
                        and j.name = 'CAISSE'
                    GROUP BY 
                        to_char(date_trunc('day',v.date), 'YYYY'),
                        to_char(date_trunc('day',v.date), 'MM')

               )
        """)  
        
class report_rate_payment_cheque(models.Model):
    _name = "report.rate.payment.cheque"
    _description = "Rate Payment cheque"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    designation = fields.Char('Type', readonly=True)
    taux = fields.Float('Taux', readonly=True, digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_payment_cheque')
        cr.execute("""
            CREATE OR REPLACE view report_rate_payment_cheque AS (
               SELECT
                        min(v.id) as id,
                        to_char(date_trunc('day',v.date), 'YYYY') as year,
                        to_char(date_trunc('day',v.date), 'MM') as month,
                        (sum (v.amount))::decimal(16,3) as taux,
                        'CHEQUE'::character varying as designation
                    FROM 
                        account_voucher v,
                        account_journal j
                    WHERE
                        j.id = v.journal_id
                        and v.type = 'receipt' 
                        and v.state in ('posted', 'confirmed')
                        and j.name LIKE 'CHEQUE%'
                    GROUP BY 
                        to_char(date_trunc('day',v.date), 'YYYY'),
                        to_char(date_trunc('day',v.date), 'MM')

               )
        """)  

class report_rate_payment_ras(models.Model):
    _name = "report.rate.payment.ras"
    _description = "Rate Payment ras"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    designation = fields.Char('Type', readonly=True)
    taux = fields.Float('Taux', readonly=True,  digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_payment_ras')
        cr.execute("""
            CREATE OR REPLACE view report_rate_payment_ras AS (
               SELECT
                        min(v.id) as id,
                        to_char(date_trunc('day',v.date), 'YYYY') as year,
                        to_char(date_trunc('day',v.date), 'MM') as month,
                        (sum (v.amount))::decimal(16,3) as taux,
                        'RETENU A LA SOURCE'::character varying as designation
                    FROM 
                        account_voucher v,
                        account_journal j
                    WHERE
                        j.id = v.journal_id
                        and v.type = 'receipt' 
                        and v.state in ('posted', 'confirmed')
                        and j.name = 'RETENU A LA SOURCE'
                    GROUP BY 
                        to_char(date_trunc('day',v.date), 'YYYY'),
                        to_char(date_trunc('day',v.date), 'MM')

               )
        """) 
        
class report_rate_payment_total(models.Model):
    _name = "report.rate.payment.total"
    _description = "Rate Payment Total"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    designation = fields.Char('Type', readonly=True)
    taux = fields.Float('Taux', readonly=True,  digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_payment_total')
        cr.execute("""
            CREATE OR REPLACE view report_rate_payment_total AS (
                SELECT
                        min(v.id) as id,
                        to_char(date_trunc('day',v.date), 'YYYY') as year,
                        to_char(date_trunc('day',v.date), 'MM') as month,
                        (sum (v.amount))::decimal(16,3) as taux,
                        'A TOTAL'::character varying as designation
                    FROM 
                        account_voucher v
                    WHERE
                        v.type = 'receipt' 
                        and v.state in ('posted', 'confirmed')
                    GROUP BY 
                        to_char(date_trunc('day',v.date), 'YYYY'),
                        to_char(date_trunc('day',v.date), 'MM')

               )
        """) 
        
class report_rate_payment(models.Model):
    _name = "report.rate.payment"
    _description = "Rate Payment"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    designation = fields.Char('Type', readonly=True)
    taux = fields.Float('Taux', readonly=True, digits=dp.get_precision('Account'))
    amount = fields.Float('Amount', readonly=True, digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_payment')
        cr.execute("""
            CREATE OR REPLACE view report_rate_payment AS (
                SELECT
                        CAST (('1' || t.id) AS INTEGER) as id,
                        t.year as year,
                        t.month as month,
                        t.taux as amount,
                        ((t.taux*100) / (select b.taux from report_rate_payment_total b where b.year = t.year and b.month = t.month))::decimal(16,3) as taux,
                        t.designation as designation
                    FROM 
                        report_rate_payment_traite t
             UNION
                 SELECT
                        CAST (('2' || v.id) AS INTEGER) as id,
                        v.year as year,
                        v.month as month,
                        v.taux as amount,
                        ((v.taux*100) / (select b.taux from report_rate_payment_total b where b.year = v.year and b.month = v.month))::decimal(16,3) as taux,
                        v.designation as designation
                    FROM 
                        report_rate_payment_virement v
             UNION
                 SELECT
                        CAST (('3' || c.id) AS INTEGER) as id,
                        c.year as year,
                        c.month as month,
                        c.taux as amount,
                        ((c.taux*100) / (select b.taux from report_rate_payment_total b where b.year = c.year and b.month = c.month))::decimal(16,3) as taux,
                        c.designation as designation
                    FROM 
                        report_rate_payment_cheque c


              UNION
                 SELECT
                        CAST (('5' || ca.id) AS INTEGER) as id,
                        ca.year as year,
                        ca.month as month,
                        ca.taux as amount,
                        ((ca.taux*100) / (select b.taux from report_rate_payment_total b where b.year = ca.year and b.month = ca.month))::decimal(16,3) as taux,
                        ca.designation as designation
                    FROM 
                        report_rate_payment_caisse ca  

               )
        """) 
 
 # key: Taux des echeances au decaissement

class report_rate_echeance_decaissement(models.Model):
    _name = "report.rate.echeance.decaissement"
    _description = "Report Rate Echeance Decaissement"
    _auto = False  

    @api.multi
    @api.depends('periode','total_dec')
    def _get_taux(self):

        periode = self._context.get('periode')
        self.periode = periode
        
        self._cr.execute("select COALESCE(sum(cc_amount_total),0) from account_invoice where type = 'in_invoice' and state not in ('draft', 'cancel', 'paid') and date_due >= current_date and date_due <= (current_date + %s)", (periode, )),
        res = self._cr.fetchone()[0]
        if self.total_dec:
            self.taux = res / self.total_dec
        else:    
            self.taux = 0.0
        
        self._cr.execute("select COALESCE(sum(cc_amount_total),0) from account_invoice where type = 'in_invoice' and state not in ('draft', 'cancel', 'paid') and date_due >= current_date and date_due <= (current_date + %s + 30)", (periode, )),
        res1 = self._cr.fetchone()[0]
        if self.total_dec:
            self.taux1 = res1 / self.total_dec
        else:   
            self.taux1 = 0.0
        
        self._cr.execute("select COALESCE(sum(cc_amount_total),0) from account_invoice where type = 'in_invoice' and state not in ('draft', 'cancel', 'paid') and date_due >= current_date and date_due <= (current_date + %s + 60)", (periode, )),
        res2 = self._cr.fetchone()[0]
        if self.total_dec:
            self.taux2 = res2 / self.total_dec
        else:    
            self.taux2 = 0.0
        
    taux = fields.Float('Taux', compute='_get_taux', multi='_get_taux', digits=dp.get_precision('Account'), default=0.0)
    taux1 = fields.Float('Taux', compute='_get_taux', multi='_get_taux', digits=dp.get_precision('Account'), default=0.0)
    taux2 = fields.Float('Taux', compute='_get_taux', multi='_get_taux', digits=dp.get_precision('Account'), default=0.0)
    periode = fields.Integer('Periode', compute='_get_taux', multi='_get_taux')
    total_dec = fields.Float('Total Decaissement', readonly=True, digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_echeance_decaissement')
        cr.execute("""
            CREATE OR REPLACE view report_rate_echeance_decaissement AS (
                SELECT
                        min(i.id) as id,
                        COALESCE(sum(cc_amount_total),0) as total_dec
                    FROM 
                        account_invoice i
                    WHERE
                        type = 'in_invoice' 
                        and state not in ('draft', 'cancel', 'paid')

               )
        """)
    

 # key: Taux des echeances a l encaissement
 
class report_rate_echeance_encaissement(models.Model):
    _name = "report.rate.echeance.encaissement"
    _description = "Report Rate Echeance Encaissement"
    _auto = False
    
    @api.one
    @api.depends('periode','total_enc')
    def _get_taux(self):
        periode = self._context.get('periode')
        self.periode = periode
        
        self._cr.execute("select COALESCE(sum(cc_amount_total),0) from account_invoice where type = 'out_invoice' and state not in ('draft', 'cancel', 'paid') and date_due >= current_date and date_due <= (current_date + %s)", (periode, )),
        res = self._cr.fetchone()[0]
        if self.total_enc:
            self.taux = res / self.total_enc
        else:    
            self.taux = 0.0
            
        self._cr.execute("select COALESCE(sum(cc_amount_total),0) from account_invoice where type = 'out_invoice' and state not in ('draft', 'cancel', 'paid') and date_due >= current_date and date_due <= (current_date + %s + 30)", (periode, )),
        res1 = self._cr.fetchone()[0]
        if self.total_enc:
            self.taux1 = res1 / self.total_enc
        else:    
            self.taux1 = 0.0
        
        self._cr.execute("select COALESCE(sum(cc_amount_total),0) from account_invoice where type = 'out_invoice' and state not in ('draft', 'cancel', 'paid') and date_due >= current_date and date_due <= (current_date + %s + 60)", (periode, )),
        res2 = self._cr.fetchone()[0]
        if self.total_enc:
            self.taux2 = res2 / self.total_enc
        else:    
            self.taux2 = 0.0
        
    taux = fields.Float('Taux', compute='_get_taux', multi='_get_taux', digits=dp.get_precision('Account'), default=0.0)
    taux1 = fields.Float('Taux', compute='_get_taux', multi='_get_taux', digits=dp.get_precision('Account'), default=0.0)
    taux2 = fields.Float('Taux', compute='_get_taux', multi='_get_taux', digits=dp.get_precision('Account'), default=0.0)
    periode = fields.Integer('Periode', compute='_get_taux', multi='_get_taux')
    total_enc = fields.Float('Total Encaissement', readonly=True, digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_echeance_encaissement')
        cr.execute("""
            CREATE OR REPLACE view report_rate_echeance_encaissement AS (
                SELECT
                        min(i.id) as id,
                        COALESCE(sum(cc_amount_total),0) as total_enc
                    FROM 
                        account_invoice i
                    WHERE
                        type = 'out_invoice' 
                        and state not in ('draft', 'cancel', 'paid')

               )
        """) 
        
 # key: Taux des retours clients (avoirs)
 
class rate_refund(models.Model):
    _name = "rate.refund"
    _description = "Rate Refund Customer"
    _auto = False
    
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_turnover = fields.Float('Company Currency Turnover', digits=dp.get_precision('Account'), readonly=True)
    designation = fields.Char('Type', readonly=True)
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_refund')
        cr.execute("""
            CREATE OR REPLACE view rate_refund AS (
                SELECT
                        min(i.id) as id,
                        to_char(date_trunc('day',i.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('day',i.date_invoice), 'MM') as month,
                        sum(i.cc_amount_total) as cc_turnover,
                        'Refund'::character varying as designation
                    FROM 
                        account_invoice i                          
                    WHERE 
                        i.type = 'out_refund' 
                        and i.state not in ('draft', 'cancel')
                    GROUP BY 
                        to_char(date_trunc('day',i.date_invoice), 'YYYY'),
                        to_char(date_trunc('day',i.date_invoice), 'MM')

               )
        """)
 
class rate_invoice(models.Model):
    _name = "rate.invoice"
    _description = "Rate Invoice Customer"
    _auto = False
    
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_turnover = fields.Float('Company Currency Turnover', digits=dp.get_precision('Account'), readonly=True)
    designation = fields.Char('Type', readonly=True)
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_invoice')
        cr.execute("""
            CREATE OR REPLACE view rate_invoice AS (
                SELECT
                        min(i.id) as id,
                        to_char(date_trunc('day',i.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('day',i.date_invoice), 'MM') as month,
                        sum(i.cc_amount_total) as cc_turnover,
                        'Invoiced'::character varying as designation
                    FROM 
                        account_invoice i                          
                    WHERE 
                        i.type = 'out_invoice' 
                        and i.state not in ('draft', 'cancel')
                    GROUP BY 
                        to_char(date_trunc('day',i.date_invoice), 'YYYY'),
                        to_char(date_trunc('day',i.date_invoice), 'MM')

               )
        """)
        
class report_rate_refund(models.Model):
    _name = "report.rate.refund"
    _description = "Rate Refund Customer"
    _auto = False
    
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_turnover = fields.Float('Company Currency Turnover', digits=dp.get_precision('Account'), readonly=True)
    designation = fields.Selection([('Invoiced','Invoiced'), ('Refund','Refund')], string='Type',readonly=True , select=True) 
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_refund')
        cr.execute("""
            CREATE OR REPLACE view report_rate_refund AS (
                 SELECT
                        CAST (('1' || r.id) AS INTEGER) as id,
                        r.year as year,
                        r.month as month,
                        (r.cc_turnover)::decimal(16,3) as cc_turnover,
                        r.designation as designation
                    FROM 
                        rate_refund r
             UNION
                 SELECT
                        CAST (('2' || i.id) AS INTEGER) as id,
                        i.year as year,
                        i.month as month,
                        (i.cc_turnover)::decimal(16,3) as cc_turnover,
                        i.designation as designation
                    FROM 
                        rate_invoice i

               )
        """)
        
 # key: Evolution CA par commercial
 
class report_salesman_evolution_turnover(models.Model):
    _name = "report.salesman.evolution.turnover"
    _description = "Evolution Turnover per Salesman"
    _auto = False
    
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)    
    date = fields.Date('Date', readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category',readonly=True)
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    cc_turnover = fields.Float('CC Turnover', required=True)
    product_classe_id = fields.Many2one('product.category', 'Product Category', readonly=True)
    partner_id = fields.Many2one('res.partner', 'Partner')
    salesman_id = fields.Many2one('res.partner', 'Salesman')
    state_id = fields.Many2one('res.country.state', string='Region')
            
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_salesman_evolution_turnover')
        cr.execute("""
            CREATE OR REPLACE view report_salesman_evolution_turnover AS (
               SELECT
                        l.id as id,
                        i.date_invoice date,
                        to_char(date_trunc('day',i.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('day',i.date_invoice), 'MM') as month,
                        i.partner_id as partner_id,
                        sum(l.price_subtotal * i.sale_rate) as cc_turnover, 
                        l.product_id as product_id,
                        pt.categ_id as categ_id,
                        pt.classe as product_classe_id,
                        r.salesman_id as salesman_id ,
                        r.state_id as state_id
                    FROM
                         account_invoice_line l,
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         product_category pc,
                         partner_categ_rel r
                        
                    WHERE  
                        pt.id=product.product_tmpl_id 
                        and pc.id=pt.categ_id
                        and product.id=l.product_id
                        and l.invoice_id=i.id
                        and i.partner_id=r.partner_id
                        and (pc.id=r.categ_id or pc.id in ( WITH RECURSIVE nodes(id) AS (
                        SELECT s1.id
                        FROM product_category s1  WHERE s1.parent_id = r.categ_id
                        UNION
                        SELECT s2.id
                        FROM product_category s2, nodes s1 WHERE s2.parent_id = s1.id
                        )
                        SELECT * FROM nodes  )    )                   
                        and i.type='out_invoice'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY
                        l.product_id,
                        pt.categ_id,
                        r.salesman_id,
                        i.partner_id,
                        l.price_subtotal,
                        i.date_invoice,
                        pt.classe,
                        r.state_id,
                        l.id
                       
                UNION
                SELECT
                        l.id as id,
                        i.date_invoice date,
                        to_char(date_trunc('day',i.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('day',i.date_invoice), 'MM') as month,
                        i.partner_id as partner_id,
                        sum((l.price_subtotal*(-1)) * i.sale_rate) as cc_turnover, 
                        l.product_id as product_id,
                        pt.categ_id as categ_id,
                        pt.classe as product_classe_id,
                        r.salesman_id as salesman_id,
                        r.state_id as state_id
                        
                    FROM
                         account_invoice_line l,
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         product_category pc,
                         partner_categ_rel r
                         
                    WHERE 
                        
                        pt.id=product.product_tmpl_id 
                        and pc.id=pt.categ_id
                        and product.id=l.product_id
                        and l.invoice_id=i.id
                        and i.partner_id=r.partner_id
                        and (pc.id=r.categ_id or pc.id in ( WITH RECURSIVE nodes(id) AS (
                        SELECT s1.id
                        FROM product_category s1  WHERE s1.parent_id = r.categ_id
                        UNION
                        SELECT s2.id
                        FROM product_category s2, nodes s1 WHERE s2.parent_id = s1.id
                        )
                        SELECT * FROM nodes  )  )  
                        
                        and i.type='out_refund'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY
                        l.product_id,
                        pt.categ_id,
                        r.salesman_id,
                        i.partner_id,
                        l.price_subtotal,
                        i.date_invoice,
                        pt.classe,
                        r.state_id,
                        l.id                        

               )
        """) 
        
 # key: Valeur des achats par famille de produit
 
class report_category_purchase(models.Model):
    _name = "report.category.purchase"
    _description = "Purchase Statistics"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'),('02','February'),('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    categ_id = fields.Many2one('product.category', 'Product Category',readonly=True)
    cc_amount = fields.Float('Amont TND', required=True)
    product_classe_id =fields.Many2one('product.category', 'Product Classe', readonly=True)
    year_current = fields.Char('Current Year', size=4, readonly=True)
    

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_category_purchase')
        cr.execute("""
            CREATE OR REPLACE view report_category_purchase AS (
                     SELECT
                        min(l.id) as id,
                        i.date_invoice as date,
                        to_char(date_trunc('day',i.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('day',i.date_invoice), 'MM') as month,
                        (sum(l.price_subtotal * i.rate) * 100) / (select sum(i.amount_total*i.rate) from account_invoice i where i.type = 'in_invoice' and i.state not in ('draft', 'cancel')) as cc_amount,
                        pc.id as categ_id,
                        pt.classe as product_classe_id,
                        (select extract('year' from current_date)) as year_current
                    FROM
                         account_invoice_line l, 
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         product_category pc
                    WHERE 
                        l.invoice_id = i.id 
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id 
                        and pc.id=pt.categ_id 
                        and i.type = 'in_invoice'
                        and i.state not in ('draft', 'cancel')
                   GROUP BY
                        pc.id,
                        i.date_invoice,                      
                        pt.classe

               )
        """)  

 # key: Taux de conversion des devis en commande
 
class report_rate_conversion_devis(models.Model):
    _name = "report.rate.conversion.devis"
    _description = "Report Rate Conversion Devis"
    _auto = False

    @api.one
    def _get_rate(self):
        from_date = self._context.get('from_date')
        self.from_date = from_date
        print from_date
        to_date = self._context.get('to_date')
        self.to_date = to_date
        print to_date
        salesman_id = self._context.get('salesman_id')
        self.salesman_id = salesman_id
        print salesman_id
        
        self._cr.execute("select v.number::decimal(16,3) FROM report_rate_conversion_devis v WHERE v.salesman_id= %s and v.date>= %s and v.date <= %s ", (salesman_id,from_date,to_date )),
        total = self._cr.fetchone()[0] or 0.0
        print total
        self._cr.execute("select count(s.id)::decimal(16,3) FROM report_rate_conversion_devis s WHERE s.salesman_id= %s and s.date>= %s and s.date <= %s and s.state = 'confirmed'", (salesman_id,from_date,to_date )),
        res = self._cr.fetchone()[0] or 0.0
        self.nbr_devis = res / total
        
        self._cr.execute("select v.amount::decimal(16,3) FROM report_rate_conversion_devis v WHERE v.salesman_id= %s and v.date>= %s and v.date <= %s ", (salesman_id,from_date,to_date )),
        total_amount = self._cr.fetchone()[0] or 0.0     
        self._cr.execute("select s.amount::decimal(16,3) FROM report_rate_conversion_devis s WHERE s.salesman_id= %s and s.date>= %s and s.date <= %s and s.state = 'confirmed'", (salesman_id,from_date,to_date )),
        res_amount = self._cr.fetchone()[0] or 0.0
        self.amount_devis = res_amount / total_amount


    id = fields.Integer('id')
    amount_devis = fields.Float('Amount Devis',readonly=True, compute='_get_rate', multi='_get_rate')
    nbr_devis = fields.Float('Number Devis', compute='_get_rate', multi='_get_rate')
    from_date = fields.Date('Date from', compute='_get_rate', multi='_get_rate')
    to_date = fields.Date('Date to', compute='_get_rate', multi='_get_rate')
    salesman_id = fields.Many2one('res.partner', 'Salesman', compute='_get_rate', multi='_get_rate')
    date = fields.Date('Date')
    number = fields.Integer('Number')
    amount = fields.Float('Amount')
    state = fields.Char('state')

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_conversion_devis')
        cr.execute("""
            CREATE OR REPLACE view report_rate_conversion_devis AS (                
                   SELECT
                        min(s.id) as id,
                        s.date_order as date,
                        count(s.id) as number,
                        sum(s.amount_total) as amount,
                        s.user_id as salesman_id,
                        s.state as state
                    FROM 
                        sale_order s
                    WHERE
                        s.state in ('confirmed', 'draft', 'sent')
                    GROUP BY
                        s.user_id,
                        s.date_order,
                        s.state

                  )
        """)
        
# key: Evolution Montant moyen commande

class report_evolution_amount_order(models.Model):
    _name = "report.evolution.amount.order"
    _description = "Amount Evolution Order"
    _auto = False

    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    amount = fields.Float('Moyen Amount EUR',readonly=True, digits=dp.get_precision('Account'))
    number = fields.Integer('Number Order')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_evolution_amount_order')
        cr.execute("""
            CREATE OR REPLACE view report_evolution_amount_order AS (
                SELECT
                        min(i.id) as id,
                        to_char(date_trunc('day',i.date_order), 'YYYY') as year,
                        to_char(date_trunc('day',i.date_order), 'MM') as month,
		        (sum(i.amount_total) / count(i.id))::decimal(16,3) as amount,
		        count(i.id) as number
                    FROM 
                        sale_order i                          
                    WHERE 
                       i.state in ('progress', 'done')
                   GROUP BY 
                       to_char(date_trunc('day',i.date_order), 'YYYY'),
                       to_char(date_trunc('day',i.date_order), 'MM')

               )
        """) 
        
# key: Taux des remplacements des titres

class total_unpaid(models.Model):
    _name = "total.unpaid"
    _description = "Total Unpaid"
    _auto = False
        
    cc_amount = fields.Float('Company Currency Amount', digits=dp.get_precision('Account'), readonly=True)
    year = fields.Integer('Year',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'total_unpaid')
        cr.execute("""
            CREATE OR REPLACE view total_unpaid AS (
                SELECT
                        min(v.id) as id,
                        (sum(v.cc_amount))::decimal(16,3) as cc_amount,
                        (select extract('year' from v.date)) as year
                    FROM 
                        account_voucher v                          
                    WHERE 
                        v.type = 'receipt'
                        and v.state in ('unpaid', 'returned','replaced')
                    GROUP BY
                        year

               )
        """)      

class report_rate_payment_replaced(models.Model):
    _name = "report.rate.payment.replaced"
    _description = "Report Rate Payment Replaced"
    _auto = False
        
    taux = fields.Float('Taux')
    year = fields.Integer('Year')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_payment_replaced')
        cr.execute("""
            CREATE OR REPLACE view report_rate_payment_replaced AS (            
                    SELECT
                        min(v.id) as id,
                        v.year,
                        round((((select sum(g.cc_amount) 
		            from account_voucher g 
			    where v.year = (select extract('year' from g.date))
			    and g.state = 'replaced') * 100) / v.cc_amount),3) as taux
                    FROM 
                        total_unpaid v
                    GROUP BY
                        year,
                        v.cc_amount
                        
               )
        """) 
        
# key 10: Taux de couverture COTUNAS

class report_ca_partner(models.Model):
    _name = "report.ca.partner"
    _description = "Report CA Partner"
    _auto = False
    
    year = fields.Char('Year', size=4, readonly=True)
    cc_turnover = fields.Float('Company Currency Turnover',readonly=True)
    partner_id = fields.Many2one('res.partner', 'Partner')   
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_ca_partner')
        cr.execute("""
            CREATE OR REPLACE view report_ca_partner AS (
                SELECT
                        min(i.id) as id,
                        to_char(date_trunc('year',i.date), 'YYYY') as year,
		                sum(i.cc_amount_total) as cc_turnover,
                        i.partner_id as partner_id
                    FROM 
                        report_invoice_refund i                  
                    GROUP BY                        
                        to_char(date_trunc('year',i.date), 'YYYY'),
                        i.partner_id
               )
        """) 
        
class report_ca_partner_cotunas(models.Model):
    _name = "report.ca.partner.cotunas"
    _description = "Report CA Partner COTUNAS"
    _auto = False
    
    year = fields.Char('Year', size=4, readonly=True)
    cc_turnover = fields.Float('Company Currency Turnover',readonly=True)
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_ca_partner_cotunas')
        cr.execute("""
            CREATE OR REPLACE view report_ca_partner_cotunas AS (
             SELECT
                        min(r.id) as id,
                        r.year as year,
		                round(sum(r.cc_turnover) *100/ (select sum(t.cc_turnover) from report_ca_partner t where r.year = t.year),3) as cc_turnover
                    FROM 
                        report_ca_partner r,
                        res_partner p
                    WHERE 
                       p.id = r.partner_id
                       and p.insured = 'O'
                    GROUP BY                        
                       r.year
               )
        """) 

# key 16: Marge brute

class line_sale_invoice(models.Model):
    _name = "line.sale.invoice"
    _description = "Turnover Statistics"
    _auto = False  

    id = fields.Integer('id', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    cc_turnover = fields.Float('Turnover', required=True)
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    cc_cost = fields.Float('Cost purchased', required=True)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'line_sale_invoice')
        cr.execute("""
            CREATE OR REPLACE view line_sale_invoice AS (
                SELECT
                        l.id as id,
                        to_char(date_trunc('year',i.date_invoice), 'YYYY') as year,
                        (sum(l.price_subtotal) * i.sale_rate) as cc_turnover,
                        l.product_id as product_id,
                        (sum(l.quantity * ir.value_float)) as cc_cost
                        
                    FROM
                         account_invoice_line l, 
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         ir_property ir
                    WHERE 
                        l.invoice_id = i.id
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id
                        and pt.id=CAST(coalesce((substring(ir.res_id FROM '[0-9]+')), '0') AS integer)
                        and ir.name ='standard_price'
                        and i.type = 'out_invoice'
                        and i.state not in ('draft', 'cancel')
                        and l.product_id is NOT NULL
                        and ir.value_float > 0.0
                    GROUP BY                        
                        to_char(date_trunc('year',i.date_invoice), 'YYYY'),
                        l.product_id,
                        l.id,
                        i.sale_rate,
                        ir.value_float
                 UNION        
                        
                SELECT
                        l.id as id,
                        to_char(date_trunc('year',i.date_invoice), 'YYYY') as year,
                        (sum(l.price_subtotal) * i.sale_rate * (-1)) as cc_turnover,
                        l.product_id as product_id,
                        (sum(l.quantity * ir.value_float * (-1))) as cc_cost
                        
                    FROM
                         account_invoice_line l, 
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         ir_property ir
                    WHERE 
                        l.invoice_id = i.id
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id
                        and pt.id=CAST(coalesce((substring(ir.res_id FROM '[0-9]+')), '0') AS integer)
                        and ir.name ='standard_price'
                        and i.type = 'out_refund'
                        and i.state not in ('draft', 'cancel')
                        and l.product_id is NOT NULL
                        and ir.value_float > 0.0
                   GROUP BY                        
                        to_char(date_trunc('year',i.date_invoice), 'YYYY'),
                        l.product_id,
                        l.id,
                        i.sale_rate,
                        ir.value_float
               )
        """)
        
class ca_marge_brute(models.Model):
    _name = "ca.marge.brute"
    _description = "CA Brute"
    _auto = False
     
    id = fields.Integer('id', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    rate = fields.Float('Rate', required=True)
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    designation = fields.Selection([('Marge (Total CA-Total PR)','Marge (Total CA-Total PR)'), ('Total PR','Total PR')], string='Designation',readonly=True , select=True)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'ca_marge_brute')
        cr.execute("""
            CREATE OR REPLACE view ca_marge_brute AS (
                 SELECT
                        ls.id as id,
                        ls.year as year,
                        (sum(ls.cc_turnover) - sum(ls.cc_cost)) as rate,
                        ls.product_id as product_id,
                        'Marge (Total CA-Total PR)'::character varying as designation
                    FROM
                         line_sale_invoice ls
                   GROUP BY
                         ls.id,
                         ls.year,
                         ls.product_id
                        
                 UNION        
                        
                 SELECT
                        ls.id as id,
                        ls.year as year,
                        (sum(ls.cc_cost)) as rate,
                        ls.product_id as product_id,
                        'Total PR'::character varying as designation
                    FROM
                         line_sale_invoice ls
                GROUP BY
                         ls.id,
                         ls.year,
                         ls.product_id
                                        
               )
        """)          

 # key 19: CA avec des clients traditionnels

class report_ca_partner_traditionnal(models.Model):
    _name = "report.ca.partner.traditionnal"
    _description = "Report CA Partner Traditionnal"
    _auto = False  

    @api.multi
    @api.depends('date', 'date_invoiced')
    def _get_ca(self):
    
        date = self._context.get('date')
        self.date = date
        date_invoiced = self._context.get('date_invoiced')
        self.date_invoiced = date_invoiced
        
        self._cr.execute("select (COALESCE(sum(cc_amount_total),0))::decimal(16,3) from report_invoice_refund i where i.date <= %s", (date_invoiced, )),
        res = self._cr.fetchone()[0]
        self.cc_turnover = res
        
        self._cr.execute("select (COALESCE(sum(cc_amount_total),0))::decimal(16,3) from report_invoice_refund i, res_partner p where p.id = i.partner_id and p.create_date >= %s and i.date <= %s", (date, date_invoiced)),
        res = self._cr.fetchone()[0]
        if self.cc_turnover:
            self.turnover_new = round(((res *100)/ self.cc_turnover), 3)
        else:    
            self.turnover_new = 0.0
            
        self._cr.execute("select (COALESCE(sum(cc_amount_total),0))::decimal(16,3) from report_invoice_refund i, res_partner p where p.id = i.partner_id and p.create_date < %s and i.date <= %s", (date, date_invoiced)),
        res = self._cr.fetchone()[0]
        if self.cc_turnover:
            self.turnover_traditionnal = round(((res *100)/ self.cc_turnover), 3)
        else:    
            self.turnover_traditionnal = 0.0                    
        
    date = fields.Date('date', compute='_get_ca', multi='_get_ca')
    date_invoiced = fields.Date('Date Invoiced', compute='_get_ca', multi='_get_ca')
    turnover_traditionnal = fields.Float('Turnover Traditionnal partner', compute='_get_ca', multi='_get_ca')
    turnover_new = fields.Float('Turnover New partner', compute='_get_ca', multi='_get_ca')

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_ca_partner_traditionnal')
        cr.execute("""
           CREATE OR REPLACE view report_ca_partner_traditionnal AS (
                SELECT
                        min(i.id) as id,
		        (sum(i.cc_amount_total))::decimal(16,3) as cc_turnover                       
                    FROM 
                        report_invoice_refund i                          


               )
        """)  
        
  # key 24: Taux de respect des délais de livraison
  
class respect_delivery_date(models.Model):
    _name = "respect.delivery.date"
    _description = "Respect Delivery Date"
    _auto = False  

    number_bl = fields.Float('Number BL')
    date = fields.Date('Date')
    date_delivery = fields.Date('Date delivery')
    month = fields.Integer('Month')
    year = fields.Integer('Year')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'respect_delivery_date')
        cr.execute("""
           CREATE OR REPLACE view respect_delivery_date AS (
                SELECT
                        min(s.id) as id,
                        s.date_done as date,
                        s.min_date as date_delivery,
                        (select extract('year' from s.date_done)) as year,
                        (select extract('month' from s.date_done)) as Month,
		                count(s.id) as number_bl
                    FROM 
                        stock_picking s,
                        stock_picking_type t
                    WHERE
                        s.picking_type_id = t.id
                        and s.state = 'done'
                        and t.code ='outgoing'
                    GROUP BY
                        s.date_done,
                        s.min_date
               )
        """)
        
class rate_respect_delivery_date(models.Model):
    _name = "rate.respect.delivery.date"
    _description = "Rate Respect Delivery Date"
    _auto = False  

    taux = fields.Float('Taux')
    month = fields.Selection([(1,'January'), (2,'February'), (3,'March'), (4,'April'),(5,'May'), (6,'June'), (7,'July'), (8,'August'), (9,'September'),(10,'October'), (11,'November'), (12,'December'),], string='Month',readonly=True , select=True)    
    year = fields.Integer('Year')

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_respect_delivery_date')
        cr.execute("""
           CREATE OR REPLACE view rate_respect_delivery_date AS (
                SELECT
                        min(s.id) as id,
                        s.year as year,
                        s.month as Month,
		        round((sum(s.number_bl) / (select sum(p.number_bl) 
		                             from respect_delivery_date p
		                             where s.year =  p.year
		                             and s.month = p.month)),3) as taux                       
                    FROM 
                        respect_delivery_date s
                    WHERE
                        date(s.date) <= date(s.date_delivery)
                   GROUP BY
                        year,
                        month

               )
        """)        

 # key 28: CA nouveaux produits
        
class report_ca_new_product(models.Model):
    _name = "report.ca.new.product"
    _description = "Report CA New Product"
    _auto = False  

    @api.multi
    @api.depends('date','date_invoiced')
    def _get_taux(self):

        date = self._context.get('date')
        self.date = date
        date_invoiced = self._context.get('date_invoiced')
        self.date_invoiced = date_invoiced
        
        self._cr.execute("select (COALESCE(sum(i.subtotal * i.sale_rate),0))::decimal(16,3) from line_invoice_refund i, product_template p where p.id = i.product_id and i.date <= %s", (date_invoiced, )),
        res = self._cr.fetchone()[0]
        self.cc_turnover = res
        
        self._cr.execute("select (COALESCE(sum(i.subtotal * i.sale_rate),0))::decimal(16,3) from line_invoice_refund i, product_template p where p.id = i.product_id and p.create_date >= %s and i.date <= %s", (date, date_invoiced)),
        res = self._cr.fetchone()[0]
        if self.cc_turnover:
            self.taux_new = round(((res *100)/ self.cc_turnover), 3)
        else:    
            self.taux_new = 0.0
            
        self._cr.execute("select (COALESCE(sum(i.subtotal * i.sale_rate),0))::decimal(16,3) from line_invoice_refund i, product_template p where p.id = i.product_id and p.create_date < %s and i.date <= %s", (date, date_invoiced)),
        res = self._cr.fetchone()[0]
        if self.cc_turnover:
            self.taux_traditionnal = round(((res *100)/ self.cc_turnover), 3)
        else:    
            self.taux_traditionnal = 0.0    
                    
    taux_new = fields.Float('Taux', compute='_get_taux', multi='_get_taux')
    taux_traditionnal = fields.Float('taux Traditionnal', compute='_get_taux', multi='_get_taux')
    date = fields.Date('Date', compute='_get_taux', multi='_get_taux')
    date_invoiced = fields.Date('Date Invoiced', compute='_get_taux', multi='_get_taux')
    cc_turnover = fields.Float('Total CA', compute='_get_taux', multi='_get_taux')
    turnover = fields.Float('Total CA', readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_ca_new_product')
        cr.execute("""
            CREATE OR REPLACE view report_ca_new_product AS (
                SELECT
                        min(l.id) as id,
		        (sum(l.subtotal * l.sale_rate))::decimal(16,3) as turnover
                    FROM 
                        line_invoice_refund l

               )
        """) 
        
# key 42: Rate discount Moyen per product category
 
class ca_line_invoice(models.Model):
    _name = "ca.line.invoice"
    _description = "Ca line invoice"
    _auto = False  

    id = fields.Integer('ID')
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Integer('Month')
    categ_id = fields.Many2one('product.category', 'Product Category')
    cc_turnover = fields.Float('Turnover')
    cc_turnover_after_discount = fields.Float('Turnover After Discount')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'ca_line_invoice')
        cr.execute("""
           CREATE OR REPLACE view ca_line_invoice AS (
                SELECT
                       l.id as id,
                       to_char(date_trunc('year',i.date_invoice), 'YYYY') as year,
                       to_char(date_trunc('month',i.date_invoice), 'MM') as month,
                       sum(l.quantity * l.price_unit * i.sale_rate) as cc_turnover_after_discount,
                       (sum(l.price_subtotal) * i.sale_rate) as cc_turnover,
                       pt.categ_id as categ_id

                    FROM
                         account_invoice_line l, 
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         product_category pc
                    WHERE 
                        l.invoice_id = i.id
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id 
                        and pc.id=pt.categ_id 
                        and i.type = 'out_invoice'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY 
                        to_char(date_trunc('year',i.date_invoice), 'YYYY'), to_char(date_trunc('month',i.date_invoice), 'MM'), pt.categ_id, l.id, i.sale_rate
                 UNION        
                        
                 SELECT
                        l.id as id,
                        to_char(date_trunc('year',i.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',i.date_invoice), 'MM') as month,
                        sum(l.quantity * l.price_unit * i.sale_rate * (-1)) as cc_turnover_after_discount,
                        (sum(l.price_subtotal) * i.sale_rate * (-1)) as cc_turnover,
                        pt.categ_id as categ_id
                   FROM
                         account_invoice_line l, 
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         product_category pc
                         
                    WHERE 
                        l.invoice_id = i.id
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id 
                        and pc.id=pt.categ_id 
                        and i.type = 'out_refund'
                        and i.state not in ('draft', 'cancel')
                   GROUP BY 
                       to_char(date_trunc('year',i.date_invoice), 'YYYY'), to_char(date_trunc('month',i.date_invoice), 'MM'), pt.categ_id, l.id, i.sale_rate
               )
        """)      
            
class report_discount_moyen(models.Model):
    _name = "report.discount.moyen"
    _description = "Report Discount Moyen"
    _auto = False  

    @api.one
    @api.depends('categ_id')
    def _get_ca(self):
    
	categ_id = self._context.get('categ_id')
        self.categ_id = categ_id
        sqlstr="""select round((((sum(ca.cc_turnover_after_discount) - sum(ca.cc_turnover)) * 100) / sum(ca.cc_turnover)), 3)
                          from ca_line_invoice ca 
                          where (ca.categ_id=%s or ca.categ_id in ( WITH RECURSIVE nodes(id) AS (
				  SELECT s1.id
				  FROM product_category s1  WHERE s1.parent_id = %s
				  UNION
				  SELECT s2.id
				  FROM product_category s2, nodes s1 WHERE s2.parent_id = s1.id
				  )
				  SELECT * FROM nodes  ))
	"""
        self._cr.execute(sqlstr, (categ_id, categ_id, ))			  
        self.rate = self._cr.fetchone()[0]
            
    id = fields.Integer('ID') 
    cc_turnover = fields.Float('Total CA', readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category', compute='_get_ca', multi='_get_ca')    
    rate = fields.Float('Rate', compute='_get_ca', multi='_get_ca')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_discount_moyen')
        cr.execute("""
             CREATE OR REPLACE view report_discount_moyen AS (
                SELECT                       
                        min(ca.id) as id,
                        (sum(ca.cc_turnover_after_discount) - sum(ca.cc_turnover)) as cc_turnover
                    FROM
                         ca_line_invoice ca

               )
        """)  

# key 42: Rate discount Moyen global

class report_discount_moyen_global(models.Model):
    _name = "report.discount.moyen.global"
    _description = "Report Discount Moyen Global"
    _auto = False  

    id = fields.Integer('ID')
    rate = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)    
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_discount_moyen_global')
        cr.execute("""
             CREATE OR REPLACE view report_discount_moyen_global AS (
                SELECT                       
                        min(ca.id) as id,
                        ca.year as year,
                        ca.month,
                        round((((sum(ca.cc_turnover_after_discount) - sum(ca.cc_turnover)) * 100) / sum(ca.cc_turnover)), 3) as rate
                    FROM
                         ca_line_invoice ca
                   GROUP BY
                         ca.year,
                         ca.month

               )
        """) 
        
# key 26: Taux de commande en retard

class order_bl(models.Model):
    _name = "order.bl"
    _description = "Order/BL"
    _auto = False  

    id = fields.Integer('ID')
    picking_count = fields.Integer('Time')   
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'order_bl')
        cr.execute("""
             CREATE OR REPLACE view order_bl AS (
               SELECT s.id as id, count(distinct(sp.id)) as picking_count 
               FROM stock_picking sp, stock_move sm, sale_order_line l, procurement_order p, sale_order s, stock_picking_type t
	       WHERE sp.picking_type_id = t.id
                        and sm.picking_id = sp.id
                        and l.order_id = s.id
                        and sm.procurement_id = p.id
                        and p.sale_line_id = l.id
                        and s.state in ('progress', 'done')
                        and t.code ='outgoing'
                        and sp.name NOT LIKE '%ret%'
		GROUP BY s.id
               )
        """)
        
class report_rate_delay_order(models.Model):
    _name = "report.rate.delay.order"
    _description = "Report Rate Delay Order"
    _auto = False  

    id = fields.Integer('ID')
    number = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    designation = fields.Char('Designation', readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_delay_order')
        cr.execute("""
             CREATE OR REPLACE view report_rate_delay_order AS (
                SELECT
                        min(s.id) as id,
                        to_char(date_trunc('year',s.date_order), 'YYYY') as year,
                        count(s.id) as number,
                        'Rate Delay Order %'::character varying as designation 
                    FROM 
                        sale_order s,
                        stock_picking sp,
                        stock_picking_type t,
                        stock_move sm,
                        sale_order_line l,
                        procurement_order p,
                        order_bl bl
                    WHERE
                        sp.picking_type_id = t.id
                        and bl.id = s.id
                        and sm.picking_id = sp.id
                        and l.order_id = s.id
                        and sm.procurement_id = p.id
                        and p.sale_line_id = l.id
                        and s.state in ('progress', 'done')
                        and t.code ='outgoing'
                        and sp.name NOT LIKE '%ret%'
                        and sp.id = (CASE WHEN bl.picking_count > 1 THEN (select stp.id from stock_picking stp, sale_order o, procurement_order p, stock_move m, sale_order_line l
                                                                           where s.id = o.id and o.id = l.order_id and l.id = p.sale_line_id and m.picking_id = stp.id and m.procurement_id = p.id                                                                   
                                                                           order by stp.date_done DESC FETCH FIRST 1 ROWS ONLY) END)
                        and date(sp.min_date) < date(sp.date_done)
                 GROUP BY 
                        to_char(date_trunc('year',s.date_order), 'YYYY')
                UNION
                
                SELECT
                        min(s.id) as id,
                        to_char(date_trunc('year',s.date_order), 'YYYY') as year,
                        count(s.id) as number,
                        'Rate Respect delivery Order %'::character varying as designation 
                    FROM 
                        sale_order s,
                        stock_picking sp,
                        stock_picking_type t,
                        stock_move sm,
                        sale_order_line l,
                        procurement_order p,
                        order_bl bl
                    WHERE
                        sp.picking_type_id = t.id
                        and bl.id = s.id
                        and sm.picking_id = sp.id
                        and l.order_id = s.id
                        and sm.procurement_id = p.id
                        and p.sale_line_id = l.id
                        and s.state in ('progress', 'done')
                        and t.code ='outgoing'
                        and sp.name NOT LIKE '%ret%'
                        and sp.id = (CASE WHEN bl.picking_count > 1 THEN (select stp.id from stock_picking stp, sale_order o, procurement_order p, stock_move m, sale_order_line l
                                                                           where s.id = o.id and o.id = l.order_id and l.id = p.sale_line_id and m.picking_id = stp.id and m.procurement_id = p.id                                                                   
                                                                           order by stp.date_done DESC FETCH FIRST 1 ROWS ONLY) END)
                        and date(sp.min_date) >= date(sp.date_done)
                 GROUP BY 
                        to_char(date_trunc('year',s.date_order), 'YYYY')

               )
        """)
        
class rate_delay_order(models.Model):
    _name = "rate.delay.order"
    _description = "Rate Delay Order"
    _auto = False  

    id = fields.Integer('ID')
    number = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    designation = fields.Selection([('Rate Delay Order %','Rate Delay Order %'), ('Rate Respect delivery Order %','Rate Respect delivery Order %')], string='Designation',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_delay_order')
        cr.execute("""
             CREATE OR REPLACE view rate_delay_order AS (
                SELECT
                        min(r.id) as id,
                        r.year as year,
                        round(((r.number * 100) / (select sum(number) from report_rate_delay_order where r.year = year)),3) as number,
                        r.designation as designation 
                    FROM 
                        report_rate_delay_order r
                   GROUP BY 
                        r.year,
                        r.number,
                        r.designation

               )
        """) 
        
# key 25: Taux de repture de stock

class report_rate_solde_out(models.Model):
    _name = "report.rate.solde.out"
    _description = "Report Rate Solde Out"
    _auto = False  

    id = fields.Integer('ID')
    number = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    designation = fields.Char('Designation', readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_solde_out')
        cr.execute("""
             CREATE OR REPLACE view report_rate_solde_out AS (
		   SELECT
                        min(sm.id) as id,
                        to_char(date_trunc('year',sp.date), 'YYYY') as year,
                        count(sm.id) as number,
                        'Solde Out %'::character varying as designation
                    FROM 
                        stock_picking sp,
                        stock_picking_type t,
                        stock_move sm
                    WHERE
                        sp.picking_type_id = t.id
                        and sm.picking_id = sp.id
                        and t.code ='outgoing'
                        and sp.state != 'cancel' 
                        and sp.backorder_id is not null
                 GROUP BY 
                        to_char(date_trunc('year',sp.date), 'YYYY')
                 UNION         
                        
                SELECT
                        min(sm.id) as id,
                        to_char(date_trunc('year',sp.date), 'YYYY') as year,
                        count(sm.id) as number,
                        'Not out of stock %'::character varying as designation
                    FROM 
                        stock_picking sp,
                        stock_picking_type t,
                        stock_move sm
                    WHERE
                        sp.picking_type_id = t.id
                        and sm.picking_id = sp.id
                        and t.code ='outgoing'
                        and sp.state != 'cancel' 
                        and sp.backorder_id is null
                   GROUP BY 
                        to_char(date_trunc('year',sp.date), 'YYYY')


               )
        """)
        
class rate_solde_out(models.Model):
    _name = "rate.solde.out"
    _description = "Rate Solde Out"
    _auto = False  

    id = fields.Integer('ID')
    number = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    designation = fields.Selection([('Solde Out %','Solde Out %'), ('Not out of stock %','Not out of stock %')], string='Designation',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_solde_out')
        cr.execute("""
             CREATE OR REPLACE view rate_solde_out AS (
                SELECT
                        min(r.id) as id,
                        r.year as year,
                        round(((r.number * 100) / (select sum(number) from report_rate_solde_out where r.year = year)),3) as number,
                        r.designation as designation 
                    FROM 
                        report_rate_solde_out r
                   GROUP BY 
                        r.year,
                        r.number,
                        r.designation

               )
        """) 
        
# key 47: Rentabilite/client

class report_rate_profitability_partner(models.Model):
    _name = "report.rate.profitability.partner"
    _description = "Report Rate Profitability Partner"
    _auto = False  

    id = fields.Integer('id', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_turnover = fields.Float('Turnover', required=True)
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    partner_id = fields.Many2one('res.partner', 'Partner',readonly=True)
    cc_cost = fields.Float('Cost purchased', required=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_profitability_partner')
        cr.execute("""
             CREATE OR REPLACE view report_rate_profitability_partner AS (
                  SELECT
                        min(l.id) as id,
                        to_char(date_trunc('year',i.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',i.date_invoice), 'MM') as month,
                        (sum(l.price_subtotal) * i.sale_rate) as cc_turnover,
                        l.product_id as product_id,
                        i.partner_id as partner_id,
                        (sum(l.quantity * ir.value_float)) as cc_cost
                        
                    FROM
                         account_invoice_line l, 
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         ir_property ir
                    WHERE 
                        l.invoice_id = i.id
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id
                        and pt.id=CAST(coalesce((substring(ir.res_id FROM '[0-9]+')), '0') AS integer)
                        and ir.name ='standard_price'
                        and i.type = 'out_invoice'
                        and i.state not in ('draft', 'cancel')
                        and l.product_id is NOT NULL
                        and ir.value_float > 0.0
                    GROUP BY                        
                        to_char(date_trunc('year',i.date_invoice), 'YYYY'),
                        to_char(date_trunc('month',i.date_invoice), 'MM'),
                        l.product_id,
                        l.id,
                        i.sale_rate,
                        ir.value_float,
                        i.partner_id
                 UNION        
                        
                SELECT
                        min(l.id) as id,
                        to_char(date_trunc('year',i.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',i.date_invoice), 'MM') as month,
                        (sum(l.price_subtotal) * i.sale_rate * (-1)) as cc_turnover,
                        i.partner_id as partner_id,
                        l.product_id as product_id,
                        (sum(l.quantity * ir.value_float * (-1))) as cc_cost
                        
                    FROM
                         account_invoice_line l, 
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         ir_property ir
                    WHERE 
                        l.invoice_id = i.id
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id
                        and pt.id=CAST(coalesce((substring(ir.res_id FROM '[0-9]+')), '0') AS integer)
                        and ir.name ='standard_price'
                        and i.type = 'out_refund'
                        and i.state not in ('draft', 'cancel')
                        and l.product_id is NOT NULL
                        and ir.value_float > 0.0
                   GROUP BY                        
                        to_char(date_trunc('year',i.date_invoice), 'YYYY'),
                        to_char(date_trunc('month',i.date_invoice), 'MM'),
                        l.product_id,
                        l.id,
                        i.sale_rate,
                        ir.value_float,
                        i.partner_id

               )
        """)

class profitability_partner(models.Model):
    _name = "profitability.partner"
    _description = "Profitability Partner"
    _auto = False  

    id = fields.Integer('id', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    cc_turnover = fields.Float('Turnover', required=True)
    partner_id = fields.Many2one('res.partner', 'Partner',readonly=True)
    cc_cost = fields.Float('Cost purchased', required=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'profitability_partner')
        cr.execute("""
             CREATE OR REPLACE view profitability_partner AS (
                  SELECT
                        min(r.id) as id,
                        r.year as year,
                        sum(r.cc_turnover) as cc_turnover,
                        sum(r.cc_cost) as cc_cost,
                        r.partner_id as partner_id
                    FROM
                         report_rate_profitability_partner r
                   WHERE 
                        r.year = to_char(date_trunc('year',current_date), 'YYYY')
                   GROUP BY
                         r.year,
                         r.partner_id
                  ORDER BY 
                         (sum(r.cc_turnover)) DESC 
                  FETCH FIRST 20 ROWS ONLY  

               )
        """)  
        
class rate_profitability_partner(models.Model):
    _name = "rate.profitability.partner"
    _description = "Rate Profitability Partner"
    _auto = False  
    _order ="cc_turnover DESC" 
    
    id = fields.Integer('id', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    marge = fields.Float('Marge', required=True)
    partner_id = fields.Many2one('res.partner', 'Partner',readonly=True)
    cc_turnover = fields.Float('Turnover', required=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_profitability_partner')
        cr.execute("""
            CREATE OR REPLACE view rate_profitability_partner AS (
                  SELECT
                        min(r.id) as id,
                        r.year as year,
                        (((sum(r.cc_turnover) - sum(r.cc_cost)) *100)/(select sum(cc_cost) from profitability_partner WHERE year = to_char(date_trunc('year',current_date), 'YYYY') and partner_id = r.partner_id))::decimal(16,3) as marge,
                        r.partner_id as partner_id,
                        sum(r.cc_turnover) as cc_turnover
                    FROM
                        profitability_partner r
                   WHERE 
                        r.year = to_char(date_trunc('year',current_date), 'YYYY')
                   GROUP BY
                         r.year,
                         r.partner_id
   

                      
                                        
               )
        """)
        
# key 64: Evolution delai moyen commande-livraison

class report_average_time_order(models.Model):
    _name = "report.average.time.order"
    _description = "Report Average Time Order"
    _auto = False  

    id = fields.Integer('ID')
    time = fields.Integer('Time')
    number = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_average_time_order')
        cr.execute("""
             CREATE OR REPLACE view report_average_time_order AS (
                SELECT
                        min(sp.id) as id,
                        count(sp.id) as number,
                        date(sp.date_done) - date(sp.date) as time,
                        to_char(date_trunc('year',sp.date), 'YYYY') as year,
                        to_char(date_trunc('month',sp.date), 'MM') as month
                    FROM 
                        stock_picking sp,
                        stock_picking_type t
                    WHERE
                        sp.picking_type_id = t.id
                        and sp.state = 'done'
                        and t.code ='outgoing'
                    GROUP BY
                        sp.date_done, 
                        sp.date 

               )
        """)
        
class average_time_order(models.Model):
    _name = "average.time.order"
    _description = "Average Time Order"
    _auto = False  

    id = fields.Integer('ID')
    average_time = fields.Float('Average Time')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'average_time_order')
        cr.execute("""
             CREATE OR REPLACE view average_time_order AS (
                SELECT
                        min(r.id) as id,
                        round((sum(r.time) / sum(r.number)),3) as average_time,
                        r.year,
                        r.month
                    FROM 
                        report_average_time_order r
                    GROUP BY
                        r.year, 
                        r.month 

               )
        """)
        
# key 65: Evolution delai moyen de facturation

class report_average_time_invoiced(models.Model):
    _name = "report.average.time.invoiced"
    _description = "Report Average Time Invoiced"
    _auto = False  

    id = fields.Integer('ID')
    time = fields.Integer('Time')
    number = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_average_time_invoiced')
        cr.execute("""
             CREATE OR REPLACE view report_average_time_invoiced AS (
                SELECT
                        min(sp.id) as id,
                        count(sp.id) as number,
                        date(i.date_invoice) - date(sp.date) as time,
                        to_char(date_trunc('year',sp.date), 'YYYY') as year,
                        to_char(date_trunc('month',sp.date), 'MM') as month
                    FROM 
                        stock_picking sp,
                        stock_picking_type t,
                        account_invoice i
                    WHERE
                        sp.picking_type_id = t.id
                        and i.id = sp.invoice_id
                        and sp.state = 'done'
                        and t.code ='outgoing'
                    GROUP BY
                        sp.date,
                        i.date_invoice

               )
        """)
        
class average_time_invoiced(models.Model):
    _name = "average.time.invoiced"
    _description = "Average Time Invoiced"
    _auto = False  

    id = fields.Integer('ID')
    average_time = fields.Float('Average Time')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'average_time_invoiced')
        cr.execute("""
             CREATE OR REPLACE view average_time_invoiced AS (
                SELECT
                        min(r.id) as id,
                        round((sum(r.time) / sum(r.number)),3) as average_time,
                        r.year,
                        r.month
                    FROM 
                        report_average_time_invoiced r
                    GROUP BY
                        r.year, 
                        r.month 

               )
        """) 
        
# key 59: Evolution delai de traitement commande achat

class report_average_time_purchase_order(models.Model):
    _name = "report.average.time.purchase.order"
    _description = "Report Average Time Purchase Order"
    _auto = False  

    id = fields.Integer('ID')
    time = fields.Integer('Time')
    number = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_average_time_purchase_order')
        cr.execute("""
             CREATE OR REPLACE view report_average_time_purchase_order AS (
                SELECT
                        min(sp.id) as id,
                        count(sp.id) as number,
                        date(sp.date_done) - date(po.date_order) as time,
                        to_char(date_trunc('year',po.date_order), 'YYYY') as year,
                        to_char(date_trunc('month',po.date_order), 'MM') as month
                    FROM 
                        stock_picking sp,
                        stock_move sm,
                        stock_picking_type t,
                        purchase_order po,
                        purchase_order_line lo
                    WHERE
                        sp.picking_type_id = t.id
                        and sp.id = sm.picking_id
                        and sm.purchase_line_id = lo.id
                        and lo.order_id = po.id
                        and sp.state = 'done'
                        and po.state in ('approved', 'done')
                        and t.code ='incoming'
                    GROUP BY
                        sp.date_done,
                        po.date_order

               )
        """)
        
class average_time_purchase_order(models.Model):
    _name = "average.time.purchase.order"
    _description = "Average Time Purchase Order"
    _auto = False  

    id = fields.Integer('ID')
    average_time = fields.Float('Average Time')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'average_time_purchase_order')
        cr.execute("""
             CREATE OR REPLACE view average_time_purchase_order AS (
                SELECT
                        min(r.id) as id,
                        round((sum(r.time) / sum(r.number)),3) as average_time,
                        r.year,
                        r.month
                    FROM 
                        report_average_time_purchase_order r
                    GROUP BY
                        r.year, 
                        r.month 

               )
        """) 
     
# key 55: taux de commande non conformes

class number_bl_transfered(models.Model):
    _name = "number.bl.transfered"
    _description = "Number BL Transfered"
    _auto = False  

    id = fields.Integer('ID')
    number = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'number_bl_transfered')
        cr.execute("""
             CREATE OR REPLACE view number_bl_transfered AS (
                SELECT
                        min(sp.id) as id,
                        count(sp.id) as number,
                        to_char(date_trunc('year',sp.date_done), 'YYYY') as year,
                        to_char(date_trunc('month',sp.date_done), 'MM') as month
                    FROM 
                        stock_picking sp,
                        stock_picking_type t
                    WHERE
                        sp.picking_type_id = t.id
                        and sp.state = 'done'
                        and sp.name NOT LIKE '%ret%'
                        and t.code ='incoming'
                    GROUP BY
                        sp.date_done

               )
        """)

class number_bc_transfered(models.Model):
    _name = "number.bc.transfered"
    _description = "Number BC Transfered"
    _auto = False  

    id = fields.Integer('ID')
    number = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'number_bc_transfered')
        cr.execute("""
             CREATE OR REPLACE view number_bc_transfered AS (
                SELECT
                        min(p.id) as id,
                        count(p.id) as number,
                        to_char(date_trunc('year',p.date_order), 'YYYY') as year,
                        to_char(date_trunc('month',p.date_order), 'MM') as month
                    FROM 
                        purchase_order p
                    WHERE
                        p.state = 'done'
                    GROUP BY
                        p.date_order

               )
        """)
        
class number_bl_return(models.Model):
    _name = "number.bl.return"
    _description = "Number BL Return"
    _auto = False  

    id = fields.Integer('ID')
    number = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'number_bl_return')
        cr.execute("""
             CREATE OR REPLACE view number_bl_return AS (
                   SELECT
                        min(sp.id) as id,
                        count(sp.id) as number,                        
                        to_char(date_trunc('year',sp.date), 'YYYY') as year,
                        to_char(date_trunc('month',sp.date), 'MM') as month
                    FROM 
                        stock_picking sp,
                        stock_picking_type t
                    WHERE
                        sp.picking_type_id = t.id
                        and t.code ='outgoing'
                        and sp.name LIKE '%ret%'
                        and sp.invoice_state != 'none'
                        and sp.state = 'done'
                    GROUP BY
                        sp.date

               )
        """)
        
        
class rate_order_returned(models.Model):
    _name = "rate.order.returned"
    _description = "Rate Order Returned"
    _auto = False  

    id = fields.Integer('ID')
    rate = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_order_returned')
        cr.execute("""
             CREATE OR REPLACE view rate_order_returned AS (
                SELECT
                        min(r.id) as id,
                        round((sum(r.number) *100/ (select sum(number) from number_bc_transfered where year = r.year)),3) as rate,
                        r.year
                    FROM 
                        number_bl_return r
                    GROUP BY
                        r.year

               )
        """) 

# key 55: taux de commande conformes

class rate_conformity_order(models.Model):
    _name = "rate.conformity.order"
    _description = "Rate Conformity Order"
    _auto = False  

    id = fields.Integer('ID')
    rate = fields.Float('Rate')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_conformity_order')
        cr.execute("""
             CREATE OR REPLACE view rate_conformity_order AS (
                SELECT
                        min(r.id) as id,
                        round((((sum(r.number) - (select sum(number) from number_bl_return where year = r.year and month = r.month)) *100)/ sum(r.number)),3) as rate,
                        r.year,
                        r.month
                    FROM 
                        number_bc_transfered r
                    GROUP BY
                        r.year,
                        r.month
              
               )
        """)
        
# key 3: Evolution du resultat exploitation

class total_sale(models.Model):
    _name = "total.sale"
    _description = "Total Sale"
    _auto = False  

    id = fields.Integer('id', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_turnover = fields.Float('Turnover', required=True)
    cc_cost = fields.Float('Cost Purchase')
    quantity = fields.Float('Quantity')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'total_sale')
        cr.execute("""
            CREATE OR REPLACE view total_sale AS (
                SELECT
                        min(i.id) as id,
                        to_char(date_trunc('year',i.date_invoice), 'YYYY')::character varying as year,
                        to_char(date_trunc('month',i.date_invoice), 'MM') as month,
                        (sum(l.quantity)) as quantity,
                        (sum(l.quantity * ir.value_float)) as cc_cost,
                        sum(i.cc_amount_total) as cc_turnover                        
                    FROM 
                         account_invoice i,
                         account_invoice_line l,
                         product_template pt, 
                         product_product product,
                         ir_property ir
                    WHERE 
                        i.type = 'out_invoice'
                        and i.id = l.invoice_id
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id
                        and pt.id=CAST(coalesce((substring(ir.res_id FROM '[0-9]+')), '0') AS integer)
                        and ir.name ='standard_price'
                        and i.state not in ('draft', 'cancel')
                        and l.product_id is NOT NULL
                        and ir.value_float > 0.0
                    GROUP BY                        
                        to_char(date_trunc('year',i.date_invoice), 'YYYY'),
                        to_char(date_trunc('month',i.date_invoice), 'MM')
                 UNION        
                        
                SELECT
                        min(i.id) as id,
                        to_char(date_trunc('year',i.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',i.date_invoice), 'MM') as month,
                        (sum(l.quantity*(-1))) as quantity,
                        (sum(l.quantity * ir.value_float*(-1))) as cc_cost,
                        (sum(i.cc_amount_total)*(-1)) as cc_turnover                       
                    FROM 
                         account_invoice i,
                         account_invoice_line l,
                         product_template pt, 
                         product_product product,
                         ir_property ir
                    WHERE 
                        i.type = 'out_refund'
                        and i.id = l.invoice_id
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id
                        and pt.id=CAST(coalesce((substring(ir.res_id FROM '[0-9]+')), '0') AS integer)
                        and ir.name ='standard_price'
                        and i.state not in ('draft', 'cancel')
                        and l.product_id is NOT NULL
                        and ir.value_float > 0.0
                    GROUP BY                        
                        to_char(date_trunc('year',i.date_invoice), 'YYYY'),
                        to_char(date_trunc('month',i.date_invoice), 'MM')
               )
        """)

class evolution_result_exploitation(models.Model):
    _name = "evolution.result.exploitation"
    _description = "Evolution Result Exploitation"
    _auto = False  

    id = fields.Integer('ID')
    taux = fields.Float('Total Sale-Total Purchase', required=True)
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'evolution_result_exploitation')
        cr.execute("""
             CREATE OR REPLACE view evolution_result_exploitation AS (
                SELECT
                        min(r.id) as id,
                        (sum(r.cc_turnover) - sum(r.cc_cost))::decimal(16,3) as taux,
                        r.year,
                        r.month
                    FROM 
                        total_sale r
                    GROUP BY
                        r.year,
                        r.month

               )
        """)
    
# key 27: Evolution des ventes des articles
 
class report_ca_product(models.Model):
    _name = "report.ca.product"
    _description = " Report CA Product"
    _auto = False  

    id = fields.Integer('ID')
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    categ_id = fields.Many2one('product.category', 'Product Category')
    cc_turnover = fields.Float('Turnover')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_ca_product')
        cr.execute("""
           CREATE OR REPLACE view report_ca_product AS (
                SELECT
                       l.id as id,
                       to_char(date_trunc('year',i.date_invoice), 'YYYY') as year,
                       to_char(date_trunc('month',i.date_invoice), 'MM') as month,
                       (sum(l.price_subtotal) * i.sale_rate) as cc_turnover,
                       pt.categ_id as categ_id,
                       l.product_id as product_id
                    FROM
                         account_invoice_line l, 
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         product_category pc
                    WHERE 
                        l.invoice_id = i.id
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id 
                        and pc.id=pt.categ_id 
                        and i.type = 'out_invoice'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY 
                        to_char(date_trunc('year',i.date_invoice), 'YYYY'), to_char(date_trunc('month',i.date_invoice), 'MM'), pt.categ_id, l.product_id, i.sale_rate, l.id
                 UNION        
                        
                 SELECT
                        l.id as id,
                        to_char(date_trunc('year',i.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('month',i.date_invoice), 'MM') as month,
                        (sum(l.price_subtotal) * i.sale_rate * (-1)) as cc_turnover,
                        pt.categ_id as categ_id,
                        l.product_id as product_id
                   FROM
                         account_invoice_line l, 
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         product_category pc
                         
                    WHERE 
                        l.invoice_id = i.id
                        and product.id=l.product_id 
                        and pt.id=product.product_tmpl_id 
                        and pc.id=pt.categ_id 
                        and i.type = 'out_refund'
                        and i.state not in ('draft', 'cancel')
                   GROUP BY 
                       to_char(date_trunc('year',i.date_invoice), 'YYYY'), to_char(date_trunc('month',i.date_invoice), 'MM'), pt.categ_id, l.product_id, i.sale_rate, l.id
               )
        """)
        
class ca_product(models.Model):
    _name = "ca.product"
    _description = "CA Product"
    _auto = False  

    id = fields.Integer('ID')
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    categ_id = fields.Many2one('product.category', 'Product Category')
    cc_turnover = fields.Float('Turnover')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'ca_product')
        cr.execute("""
           CREATE OR REPLACE view ca_product AS (
                SELECT
                       min(r.id) as id,
                       r.year as year,
                       r.month as month,
                       sum(r.cc_turnover) as cc_turnover,
                       r.categ_id as categ_id,
                       r.product_id as product_id
                    FROM
                         report_ca_product r
                    GROUP BY 
                       r.month,
                       r.year,
                       r.categ_id,
                       r.product_id
               )
        """)
        
 # key 35: Evolution CA des clients important

class top_20_partner(models.Model):
    _name = "top.20.partner"
    _description = "Top 20 Partner"
    _auto = False
    _order = "cc_turnover DESC"

    id = fields.Integer('id', readonly=True)
    cc_turnover = fields.Float('Turnover', required=True)
    partner_id = fields.Many2one('res.partner', 'Partner',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'top_20_partner')
        cr.execute("""
             CREATE OR REPLACE view top_20_partner AS (
                   SELECT
                        min(r.id) as id,
                        r.partner_id as partner_id,
                        sum(r.cc_amount_total) as cc_turnover
                    FROM
                         report_invoice_refund r
                   WHERE 
                        (select extract('year' from r.date)) = ((select extract('year' from current_date))-1)
                   GROUP BY
                         r.partner_id
                  ORDER BY 
                         (sum(r.cc_amount_total)) DESC 
                  FETCH FIRST 20 ROWS ONLY   

               )
        """) 
        
class report_ca_partner_important(models.Model):
    _name = "report.ca.partner.important"
    _description = "Report CA Partner Important"
    _auto = False
    _order = "cc_turnover DESC"

    id = fields.Integer('id', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([(1,'January'), (2,'February'), (3,'March'), (4,'April'),(5,'May'), (6,'June'), (7,'July'), (8,'August'), (9,'September'),(10,'October'), (11,'November'), (12,'December'),], string='Month',readonly=True , select=True)
    cc_turnover = fields.Float('CA Partner Important')
    partner_id = fields.Many2one('res.partner', 'Partner',readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_ca_partner_important')
        cr.execute("""
             CREATE OR REPLACE view report_ca_partner_important AS (
                  SELECT
                        min(r.id) as id,
                        (select extract('year' from r.date)) as year,
                        (select extract('month' from r.date)) as month,
                        round(sum(r.cc_amount_total) / (select sum(cc_amount_total) from report_invoice_refund where (select extract('year' from r.date)) = (select extract('year' from date)) and (select extract('month' from r.date)) = (select extract('month' from date))), 3) as cc_turnover,
                        r.partner_id as partner_id
                    FROM
                         report_invoice_refund r,
                         top_20_partner t
                   WHERE 
                        (select extract('year' from r.date)) = (select extract('year' from current_date))
                        and t.partner_id = r.partner_id
                   GROUP BY
                         (select extract('month' from r.date)),
                         (select extract('year' from r.date)),
                         r.partner_id,
                         r.date
               )
        """) 
        
# key 29:Evolution de la couverture moyenne de stock

class value_stock_inventory(models.Model):
    _name = "value.stock.inventory"
    _description = "Value Stock Inventory"
    _auto = False  

    id = fields.Integer('ID')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Integer('Month')
    date = fields.Date('Date')
    quantity = fields.Float('Quantity')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'value_stock_inventory')
        cr.execute("""
           CREATE OR REPLACE view value_stock_inventory AS (               
                select
                p.id as id,
                p.id as product_id,
                (select extract('year' from max(s.date))) as year,
                (select extract('month' from max(s.date))) as Month,
                max(s.date) as date,
                l.product_qty as quantity
            from
                product_product p
                    left join (
                        stock_inventory_line l
                        inner join stock_inventory s on (l.inventory_id=s.id and s.state = 'done')
                    ) on (p.id=l.product_id)
                    left join stock_move m on (m.product_id=p.id and m.state = 'done')
                group by p.id, l.product_qty

               )
        """)
        
class value_stock_outgoing(models.Model):
    _name = "value.stock.outgoing"
    _description = "Value Stock Outgoing"
    _auto = False  

    id = fields.Integer('ID')
    day = fields.Char('Day', size=4, readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Integer('Month')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    quantity = fields.Float('Quantity')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'value_stock_outgoing')
        cr.execute("""
           CREATE OR REPLACE view value_stock_outgoing AS (
                SELECT
                        s.id as id,
                        p.id as product_id,
                        (select extract('day' from sm.date)) as day,
                        (select extract('year' from sm.date))::character varying as year,
                        (select extract('month' from sm.date)) as Month,
                        sum(sm.product_uom_qty) as quantity                  
                    FROM 
                        stock_picking s,
                        stock_picking_type t,
                        product_product p,
                        stock_move sm,
                        value_stock_inventory r
                    WHERE
                        s.picking_type_id = t.id
                        and sm.picking_id = s.id
                        and sm.product_id = p.id
                        and r.product_id =  sm.product_id
                        and s.state = 'done'
                        and t.code ='outgoing'
                        and (CASE 
				 WHEN r.date is not null THEN r.date < sm.date
                             END)
                    GROUP BY
                        sm.date,
                        p.id,
                        s.id

               )
        """)

class value_stock_incoming(models.Model):
    _name = "value.stock.incoming"
    _description = "Value Stock Incoming"
    _auto = False  

    id = fields.Integer('ID')
    day = fields.Char('Day', size=4, readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Integer('Month')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    quantity = fields.Float('Quantity')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'value_stock_incoming')
        cr.execute("""
           CREATE OR REPLACE view value_stock_incoming AS (
                SELECT
                        s.id as id,
                        p.id as product_id,
                        (select extract('day' from sm.date)) as day,
                        (select extract('year' from sm.date))::character varying as year,
                        (select extract('month' from sm.date)) as Month,
                        sum(sm.product_uom_qty) as quantity                 
                    FROM 
                        stock_picking s,
                        stock_picking_type t,
                        product_product p,
                        stock_move sm,
                        value_stock_inventory r
                    WHERE
                        s.picking_type_id = t.id
                        and sm.picking_id = s.id
                        and sm.product_id = p.id
                        and r.product_id =  sm.product_id
                        and s.state = 'done'
                        and t.code ='incoming'
                        and (CASE 
				 WHEN r.date is not null THEN r.date < sm.date
                             END)
                    GROUP BY
                        sm.date,
                        p.id,
                        s.id

               )
        """)
        
class value_stock(models.Model):
    _name = "value.stock"
    _description = "Value Stock"
    _auto = False  

    id = fields.Integer('ID')
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([(1,'January'), (2,'February'), (3,'March'), (4,'April'),(5,'May'), (6,'June'), (7,'July'), (8,'August'), (9,'September'),(10,'October'), (11,'November'), (12,'December'),], string='Month',readonly=True , select=True)    
    value = fields.Float('Value')
    quantity = fields.Float('Quantity')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'value_stock')
        cr.execute("""
           CREATE OR REPLACE view value_stock AS (
                SELECT
                        min(i.id) as id,
                        i.month as month,
                        i.year::character varying as year,
                        (sum(inv.quantity) + (sum(i.quantity) - sum(out.quantity))) as quantity,
                        ((sum(inv.quantity) + (sum(i.quantity) - sum(out.quantity))) * pt.currency_list_price) as value
                    FROM 
                        value_stock_incoming i,
                        value_stock_outgoing out,
                        value_stock_inventory inv,
                        product_template pt,
                        product_product p
                    WHERE
                       p.id = out.product_id
                       and p.id = i.product_id
                       and inv.product_id = p.id
                       and pt.id = p.product_tmpl_id
                    GROUP BY
                        i.year,
                        i.month,
                        pt.currency_list_price

               )
        """)

# key 51: Evolution delai moyen commande-reception

class order_br(models.Model):
    _name = "order.br"
    _description = "Order/BR"
    _auto = False  

    id = fields.Integer('ID')
    picking_count = fields.Integer('Time')   
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'order_br')
        cr.execute("""
             CREATE OR REPLACE view order_br AS (
               SELECT po.id as id, count(distinct(p.id)) as picking_count FROM stock_picking p, stock_move m, purchase_order_line pol, purchase_order po, stock_picking_type t
		WHERE po.id = pol.order_id and pol.id = m.purchase_line_id and m.picking_id = p.id and po.state = 'done' and p.picking_type_id = t.id and t.code ='incoming' and p.name NOT LIKE '%ret%'
		GROUP BY po.id
               )
        """)
        
class time_order_br(models.Model):
    _name = "time.order.br"
    _description = "Time Order/BR"
    _auto = False  

    id = fields.Integer('ID')
    time = fields.Integer('Time')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'time_order_br')
        cr.execute("""
             CREATE OR REPLACE view time_order_br AS (
                SELECT
                        po.id as id,
                        date(po.minimum_planned_date) - date(sp.date_done) as time,
                        to_char(date_trunc('year',sp.date_done), 'YYYY') as year,
                        to_char(date_trunc('month',sp.date_done), 'MM') as month
                    FROM
                        purchase_order po,
                        stock_picking sp,
                        stock_move sm,
                        purchase_order_line lo,
                        stock_picking_type t,
                        order_br br
                    WHERE
                        sp.picking_type_id = t.id
                        and sm.picking_id = sp.id
                        and sm.purchase_line_id = lo.id
                        and lo.order_id = po.id
                        and po.state = 'done'
                        and sp.state = 'done'
                        and t.code ='incoming'
                        and sp.name NOT LIKE '%ret%'
                        and br.id = po.id
                        and sp.id = (CASE WHEN br.picking_count > 1 THEN (select s.id from stock_picking s, purchase_order o, stock_move m, purchase_order_line l, stock_picking_type st 
                                                                           where o.id = po.id and o.id = l.order_id and l.id = m.purchase_line_id and m.picking_id = s.id and o.state='done' and s.state='done'
                                                                  order by s.date_done DESC FETCH FIRST 1 ROWS ONLY) END)
                    GROUP BY
                        po.id,
                        po.minimum_planned_date, 
                        sp.date_done,
                        to_char(date_trunc('year',sp.date_done), 'YYYY'),
                        to_char(date_trunc('month',sp.date_done), 'MM')

               )
        """)

class evolution_time_order_br(models.Model):
    _name = "evolution.time.order.br"
    _description = "Evolution Time Order/BR"
    _auto = False  

    id = fields.Integer('ID')
    time = fields.Integer('Time')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'evolution_time_order_br')
        cr.execute("""
             CREATE OR REPLACE view evolution_time_order_br AS (
                SELECT
                        min(t.id) as id,
                        sum(t.time) as time,
                        t.year as year,
                        t.month as month
                    FROM
                        time_order_br t
                    GROUP BY
                        t.month,
                        t.year

               )
        """)

# key 53: Taux de reception on-time

class receipt_on_time(models.Model):
    _name = "receipt.on.time"
    _description = "Receipt On Time"
    _auto = False  

    id = fields.Integer('ID')
    number = fields.Integer('Time')
    year = fields.Integer('Year')   
    month = fields.Integer('month')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'receipt_on_time')
        cr.execute("""
             CREATE OR REPLACE view receipt_on_time AS (
                 SELECT
                        sp.id as id,
                        count(sp.id) as number,
                        to_char(date_trunc('year',sp.date_done), 'YYYY') as year,
                        to_char(date_trunc('month',sp.date_done), 'MM') as month
                    FROM
                        purchase_order po,
                        stock_picking sp,
                        stock_move sm,
                        purchase_order_line lo,
                        stock_picking_type t
                    WHERE
                        sp.picking_type_id = t.id
                        and sp.id = sm.picking_id
                        and sm.purchase_line_id = lo.id
                        and lo.order_id = po.id
                        and po.state = 'done'
                        and sp.state = 'done'
                        and t.code ='incoming'
                        and sp.name NOT LIKE '%ret%'
                        and date(po.minimum_planned_date) >= date(sp.date_done)
                    GROUP BY
                        sp.id,
                        to_char(date_trunc('year',sp.date_done), 'YYYY'),
                        to_char(date_trunc('month',sp.date_done), 'MM')

               )
        """)
  
class rate_receipt_on_time(models.Model):
    _name = "rate.receipt.on.time"
    _description = "Rate Receipt On-time"
    _auto = False  

    id = fields.Integer('ID')
    taux = fields.Float('Time')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_receipt_on_time')
        cr.execute("""
             CREATE OR REPLACE view rate_receipt_on_time AS (
                SELECT
                        min(t.id) as id,
                        round((sum(t.number)*100 / ( SELECT count(sp.id) 
                                          FROM stock_picking sp, stock_picking_type st 
                                          WHERE sp.picking_type_id = st.id and sp.state = 'done' 
                                          and st.code ='incoming' and sp.name NOT LIKE '%ret%'
                                          and t.month = to_char(date_trunc('month',sp.date_done), 'MM')
                                          and t.year = to_char(date_trunc('year',sp.date_done), 'YYYY')
                                          GROUP BY
                                           to_char(date_trunc('year',sp.date_done), 'YYYY'),
                                           to_char(date_trunc('month',sp.date_done), 'MM'))),3) as taux,
                        t.month,
                        t.year
                    FROM
                        receipt_on_time t
                    GROUP BY
                        t.month,
                        t.year

               )
        """)
        
# key 54: Taux de reception en redard

class receipt_delay(models.Model):
    _name = "receipt.delay"
    _description = "Receipt Delay"
    _auto = False  

    id = fields.Integer('ID')
    number = fields.Integer('Time')
    year = fields.Integer('Year')   
    month = fields.Integer('month')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'receipt_delay')
        cr.execute("""
             CREATE OR REPLACE view receipt_delay AS (
                 SELECT
                        sp.id as id,
                        count(sp.id) as number,
                        to_char(date_trunc('year',sp.date_done), 'YYYY') as year,
                        to_char(date_trunc('month',sp.date_done), 'MM') as month
                    FROM
                        purchase_order po,
                        stock_picking sp,
                        stock_move sm,
                        purchase_order_line lo,
                        stock_picking_type t
                    WHERE
                        sp.picking_type_id = t.id
                        and sp.id = sm.picking_id
                        and sm.purchase_line_id = lo.id
                        and lo.order_id = po.id
                        and po.state = 'done'
                        and sp.state = 'done'
                        and t.code ='incoming'
                        and sp.name NOT LIKE '%ret%'
                        and date(po.minimum_planned_date) < date(sp.date_done)
                    GROUP BY
                        sp.id,
                        to_char(date_trunc('year',sp.date_done), 'YYYY'),
                        to_char(date_trunc('month',sp.date_done), 'MM')

               )
        """)
  
class rate_receipt_delay(models.Model):
    _name = "rate.receipt.delay"
    _description = "Rate Receipt Delay"
    _auto = False  

    id = fields.Integer('ID')
    taux = fields.Float('Time')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_receipt_delay')
        cr.execute("""
             CREATE OR REPLACE view rate_receipt_delay AS (
                SELECT
                        min(t.id) as id,
                        round((sum(t.number)*100 / ( SELECT count(sp.id) 
                                          FROM stock_picking sp, stock_picking_type st 
                                          WHERE sp.picking_type_id = st.id and sp.state = 'done' 
                                          and st.code ='incoming' and sp.name NOT LIKE '%ret%'
                                          and t.month = to_char(date_trunc('month',sp.date_done), 'MM')
                                          and t.year = to_char(date_trunc('year',sp.date_done), 'YYYY')
                                          GROUP BY
                                           to_char(date_trunc('year',sp.date_done), 'YYYY'),
                                           to_char(date_trunc('month',sp.date_done), 'MM'))),3) as taux,
                        t.month,
                        t.year
                    FROM
                        receipt_delay t
                    GROUP BY
                        t.month,
                        t.year

               )
        """)
        
# key 68: Taux de reference inventoriees

class reference_inventory(models.Model):
    _name = "reference.inventory"
    _description = "Reference Inventory"
    _auto = False  

    id = fields.Integer('ID')
    number = fields.Integer('Number Reference Inventory')
    year = fields.Integer('Year')   
    month = fields.Integer('month')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'reference_inventory')
        cr.execute("""
             CREATE OR REPLACE view reference_inventory AS (
                 SELECT
                        sm.id as id,
                        count(sm.id) as number,
                        date(si.date) as date,
                        to_char(date_trunc('year',si.date), 'YYYY') as year,
                        to_char(date_trunc('month',si.date), 'MM') as month
                    FROM
                        stock_inventory si,
                        stock_move sm
                    WHERE
                        si.id = sm.inventory_id
                        and si.state = 'done'
                    GROUP BY
                        sm.id,
                        si.date

               )
        """)
class report_rate_reference_inventory(models.Model):
    _name = "report.rate.reference.inventory"
    _description = "Report Rate Reference Inventory"
    _auto = False  

    id = fields.Integer('ID')
    taux = fields.Float('Time')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rate_reference_inventory')
        cr.execute("""
             CREATE OR REPLACE view report_rate_reference_inventory AS (
                SELECT
                        min(r.id) as id,
                        round(((sum(r.number) / ( SELECT count(p.id) 
                                          FROM product_product p
                                          WHERE p.create_date <= r.date))*100),3) as taux,
                        r.month,
                        r.year
                    FROM
                        reference_inventory r
                    GROUP BY
                        r.date,
                        r.month,
                        r.year

               )
        """) 
class rate_reference_inventory(models.Model):
    _name = "rate.reference.inventory"
    _description = "Rate Reference Inventory"
    _auto = False  

    id = fields.Integer('ID')
    taux = fields.Float('Time')
    year = fields.Char('Year', size=4, readonly=True)   
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'rate_reference_inventory')
        cr.execute("""
             CREATE OR REPLACE view rate_reference_inventory AS (
                SELECT
                        min(r.id) as id,
                        sum(r.taux) as taux,
                        r.month,
                        r.year
                    FROM
                        report_rate_reference_inventory r
                    GROUP BY
                        r.month,
                        r.year

               )
        """)
          
 # key 39: Evolution du delai de reglement
 
class total_payment(models.Model):
    _name = "total.payment"
    _description = "Total Payment"
    _auto = False
        
    id = fields.Integer('ID')
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_amount = fields.Float('Company Currency Amount')
    partner_id = fields.Many2one('res.partner', 'Partner')
    designation = fields.Char('Designation', readonly=True)  
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'total_payment')
        cr.execute("""
            CREATE OR REPLACE view total_payment AS (
                SELECT
                        min(v.id) as id,
                        (select extract('month' from v.date)) as month,
                        (select extract('year' from v.date)) as year,
                        v.partner_id as partner_id, 
                        sum(v.cc_amount) as cc_amount,                                              
                        'Payment'::character varying as designation
                    FROM 
                        account_voucher v                          
                    WHERE 
                        v.type = 'receipt'
                        and v.state in ('posted', 'confirmed')
                    GROUP BY
                        month,
                        year,
                        partner_id

               )
        """)
 
class total_invoiced_not_payed(models.Model):
    _name = "total.invoiced.not.payed"
    _description = "Total Invoiced Not payed"
    _auto = False
    
    id = fields.Integer('ID')
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_amount = fields.Float('Company Currency Turnover')
    partner_id = fields.Many2one('res.partner', 'Partner')
    designation = fields.Char('Designation', readonly=True)
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'total_invoiced_not_payed')
        cr.execute("""
            CREATE OR REPLACE view total_invoiced_not_payed AS (
                SELECT
                        min(i.id) as id,
                        (select extract('month' from i.date_invoice)) as month,
                        (select extract('year' from i.date_invoice)) as year,                        
                        i.partner_id as partner_id,
                        (sum(i.cc_amount_total)) as cc_amount,
                        'Balance'::character varying as designation
                    FROM 
                        account_invoice i                          
                    WHERE 
                        i.type = 'out_invoice' 
                        and i.state not in ('draft', 'cancel')
                    GROUP BY
                        (select extract('month' from i.date_invoice)),
                        (select extract('year' from i.date_invoice)),
                        i.partner_id

               )
        """)
        
class evolution_time_payment(models.Model):
    _name = "evolution.time.payment"
    _description = "Evolution Time Payment"
    _auto = False  
        
    id = fields.Integer('ID')
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    cc_amount = fields.Float('Company Currency Turnover')
    partner_id = fields.Many2one('res.partner', 'Partner')
    designation = fields.Selection([('Balance','Balance'), ('Payment','Payment')], string='Desingation',readonly=True , select=True)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'evolution_time_payment')
        cr.execute("""
           CREATE OR REPLACE view evolution_time_payment AS (
                SELECT
                        CAST (('1' || min(i.id)) AS INTEGER) as id,
                        i.year as year,
                        i.month as month,
                        (sum(i.cc_amount) - (select sum(cc_amount) from total_payment where year = i.year and month = i.month and partner_id = i.partner_id)) as cc_amount,
                        i.partner_id as partner_id,
                        i.designation as designation
                    FROM 
                        total_invoiced_not_payed i
                   GROUP BY
                        i.year,
                        i.month,
                        i.partner_id,
                        i.designation
             UNION
                 SELECT
                        CAST (('2' || min(p.id)) AS INTEGER) as id,
                        p.year as year,
                        p.month as month,
                        p.partner_id as partner_id,
                        sum(p.cc_amount) as cc_amount,
                        p.designation as designation
                    FROM 
                        total_payment p
                  GROUP BY
                        p.year,
                        p.month,
                        p.partner_id,
                        p.designation

               )
        """)
              
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
