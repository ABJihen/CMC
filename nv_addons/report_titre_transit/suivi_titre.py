# -*- coding: utf-8 -*-
from datetime import datetime
from openerp import models, fields, api
from openerp.tools.translate import _

class report_suivi_titre(models.Model):
    _name = "report.suivi.titre"
    _auto = False
    
    titre_id = fields.Integer('Titre', readonly=True)
    date = fields.Date('Date', readonly=True)
    amount = fields.Float('Montant', readonly=True)
    titre_used_amount = fields.Float('Montant Utilise', readonly=True)
    currency_id = fields.Many2one('res.currency','Devise', readonly=True)
    partner_id = fields.Many2one('res.partner', 'Partenaire', related='voucher_id.partner_id')
    #bank_id = fields.Many2one('res.bank','Banque', readonly=True)
    invoice_id = fields.Many2one('account.invoice','Facture', readonly=True)
    invoice = fields.Char('Facture',related='invoice_id.number', readonly=True)
    voucher_id = fields.Many2one('account.voucher','Payement', readonly=True)
    currency = fields.Many2one('res.currency','Voucher Devise', readonly=True)
    pay_amount = fields.Float('Montant Paye', readonly=True)
    
    
    
    
    
    
    
    
    def init(self, cr):
        cr.execute("DROP VIEW IF EXISTS report_suivi_titre")
        cr.execute("""
        CREATE OR REPLACE view report_suivi_titre AS 
        SELECT
            ROW_NUMBER() OVER (ORDER BY s.date) as id,
            s.titre_id,
            s.date,
            s.amount,
            s1.titre_used_amount,
            s.currency_id,
            s.partner_id,
            s.bank_id,
            s.invoice_id,
            s.voucher_id,
            s.currency,
            s.pay_amount
        FROM (
            SELECT 
                t.name AS titre_id,
                t.domicilation_date AS date,
                t.amount AS amount,
                t.currency_id AS currency_id,
                t.partner_id AS partner_id ,
                t.bank_domicilation_id AS bank_id,
                a.id AS invoice_id,
                av.id AS  voucher_id,
                cp.currency_id AS currency,
                CASE 
                    WHEN t.currency_id=1 AND a.type= 'out_invoice' THEN ROUND(v.amount/a.sale_rate, 3)
                    WHEN t.currency_id=1 AND a.type= 'out_refund' THEN ROUND(-1*v.amount/a.sale_rate, 3)
                    WHEN t.currency_id !=1 AND a.type= 'out_invoice' THEN v.amount
                    ELSE -1*v.amount 
                END AS pay_amount
            FROM 
                account_move_line m, account_invoice a, transit_titre t, account_voucher_line v, account_voucher av, res_company cp
            WHERE 
                m.move_id=a.move_id
                AND v.move_line_id=m.id
                AND av.id=v.voucher_id
                AND a.transit_titre_id=t.id
                AND t.state='validated'
                AND t.domicilation_date >='2016-01-01'
                AND v.amount !=0
                AND m.company_id=cp.id
            ORDER BY t.name
        ) s
        LEFT JOIN (
            SELECT 
                s.titre_id,   
                SUM(s.pay_amount) AS titre_used_amount
            FROM (
                SELECT 
                    
                    t.name AS titre_id,
                    t.domicilation_date AS date,
                    t.amount AS amount,
                    t.currency_id AS currency_id,
                    t.partner_id AS partner_id ,
                    t.bank_domicilation_id AS bank_id,
                    a.id AS invoice_id,
                    av.id AS  voucher_id,
                    CASE 
                        WHEN t.currency_id=1 AND a.type= 'out_invoice' THEN ROUND(v.amount/a.sale_rate, 3)
                        WHEN t.currency_id=1 AND a.type= 'out_refund' THEN ROUND(-1*v.amount/a.sale_rate, 3)
                        WHEN t.currency_id !=1 AND a.type= 'out_invoice' THEN v.amount
                        ELSE -1*v.amount 
                    END AS pay_amount
                FROM 
                    account_move_line m, account_invoice a, transit_titre t, account_voucher_line v, account_voucher av
                WHERE 
                    m.move_id=a.move_id
                    AND v.move_line_id=m.id
                    AND av.id=v.voucher_id
                    AND a.transit_titre_id=t.id
                    AND t.state='validated'
                    AND t.domicilation_date >='2016-01-01'
                    AND v.amount !=0
                ORDER BY t.name
            ) s
            GROUP BY s.titre_id
        ) s1
        ON s.titre_id=s1.titre_id
        ORDER BY s.titre_id, s.date
        """)
