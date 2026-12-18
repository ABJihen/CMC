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

from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp

class customer_account(models.Model):

    _name='customer.account'
    _auto=False
    _description='ACCOUNT CUSTOMER'

    id=fields.Integer(string='id',readonly=True)
    partner_id=fields.Many2one('res.partner',string='Customer',readonly=True)
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)
    journal_id=fields.Many2one('account.journal',string='Journal',readonly=True)
    invoice_voucher_id=fields.Float(string='invoice_voucher_id',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    date=fields.Datetime(string='DATE',readonly=True)
    debit=fields.Float(string='Debit',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='Credit',readonly=True,digits=dp.get_precision('Account'))
    state=fields.Selection([('draft','Draft'),('proforma','Pro-forma'),('proforma2','Pro-forma'),('open','Open'),('paid','Paid'),('unpaid','Unpaid'),('confirmed','Confirmed'),('cancel','Cancelled'),('returned','Returned'),('replaced','Replaced'),('posted','Posted')],string='Status',readonly=True)
    type=fields.Char(string='Type',readonly=True) 
    state_id=fields.Many2one('res.country.state',string='Region',readonly=True)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'customer_account')
        cr.execute("""
            CREATE OR REPLACE VIEW customer_account AS
            (
            SELECT * from
            (
            SELECT CAST (('1' || account_invoice.id) AS INTEGER) as id , account_invoice.id as invoice_voucher_id,
                account_invoice.id as invoice_id,null as voucher_id, date_invoice as date,res_partner.state_id as state_id,
                 ('Facture No:' || account_invoice.number) as mouvement,account_invoice.state as state,
                 cc_amount_total as debit,null as credit,partner_id as partner_id ,journal_id as journal_id,
                 'DEBIT' as type FROM account_invoice ,res_partner WHERE account_invoice.type ='out_invoice'
                and account_invoice.state in ('paid','open')  and account_invoice.partner_id=res_partner.id
            UNION
            SELECT  
                CAST (('2' || account_voucher.id) AS INTEGER) as id, account_voucher.id as invoice_voucher_id,null as invoice_id,
                account_voucher.id as voucher_id, account_voucher.date as date,res_partner.state_id as state_id,
                ('REG:' || account_journal.name || ' ' || account_voucher.reference) as mouvement, account_voucher.state as state, null as debit,
                 cc_amount as credit,partner_id as partner_id ,journal_id as journal_id,'CREDIT' as type
                FROM account_voucher, account_journal ,res_partner
                WHERE (account_journal.name like 'CHEQ%')
                AND account_voucher.state in ('confirmed','posted','unpaid','returned','replaced') AND account_voucher.type= 'receipt'
                AND account_voucher.journal_id=account_journal.id and res_partner.id=account_voucher.partner_id
            UNION
            SELECT
                CAST (('2' || account_voucher.id) AS INTEGER) as id, account_voucher.id as invoice_voucher_id,null as invoice_id,
                account_voucher.id as voucher_id, account_voucher.date as date,res_partner.state_id as state_id,
                ('REG:' || account_journal.name || ' ECHEANCE LE: ' || account_voucher.due_date) as mouvement, account_voucher.state as state, null as debit,
                 cc_amount as credit,partner_id as partner_id ,journal_id as journal_id,'CREDIT' as type
                FROM account_voucher, account_journal ,res_partner
                WHERE (account_journal.name like 'TRAITE%')
                AND account_voucher.state in ('confirmed','posted','unpaid','returned','replaced') AND account_voucher.type= 'receipt'
                AND account_voucher.journal_id=account_journal.id and res_partner.id=account_voucher.partner_id
            UNION
            SELECT
                CAST (('3' || account_invoice.id) AS INTEGER) as id , account_invoice.id as invoice_voucher_id,
                account_invoice.id as invoice_id,null as voucher_id, date_invoice as date,res_partner.state_id as state_id,
                ('F.Avoir No:' || account_invoice.number) as mouvement, account_invoice.state as state, cc_amount_total*(-1) as debit,
                null as credit,partner_id as partner_id,journal_id as journal_id,'DEBIT' as type FROM account_invoice ,res_partner
                WHERE account_invoice.type ='out_refund' and account_invoice.state in ('paid','open') and account_invoice.partner_id=res_partner.id
            
            UNION
            SELECT
                CAST (('4' || account_voucher.id) AS INTEGER) as id, account_voucher.id as invoice_voucher_id,null as invoice_id,
                account_voucher.id as voucher_id, date_unpaid as date,res_partner.state_id as state_id,
                ('RETOUR IMPAYES:' || account_journal.name) as mouvement, 'unpaid' as state, cc_amount as debit,
                null as credit,partner_id as partner_id ,journal_id as journal_id,'DEBIT' as type
                FROM account_voucher,account_journal,res_partner
                where account_voucher.state in ('unpaid','returned','replaced') AND account_voucher.type = 'receipt'
                AND account_voucher.journal_id=account_journal.id and res_partner.id=account_voucher.partner_id
            UNION
             SELECT
                CAST (('5' || account_voucher.id) AS INTEGER) as id , account_voucher.id as invoice_voucher_id,
                null as invoice_id,account_voucher.id as voucher_id, account_voucher.date as date,res_partner.state_id as state_id,
                ('RETOUR IMPAYES:' || account_journal.name) as mouvement, 'unpaid' as state, amount as debit,null as credit,
                partner_id as partner_id ,journal_id as journal_id,'DEBIT' as type FROM account_voucher,account_journal,res_partner
                WHERE state in ('posted') and account_voucher.type = 'sale' AND account_voucher.journal_id=account_journal.id
                AND res_partner.id=account_voucher.partner_id
            UNION
            SELECT 
                CAST (('6' || account_voucher.id) AS INTEGER) as id , account_voucher.id as invoice_voucher_id,
                null as invoice_id,account_voucher.id as voucher_id, account_voucher.date as date,res_partner.state_id as state_id,
                ('REG:' || account_journal.name) as mouvement, account_voucher.state as state,null as debit, cc_amount as credit,
                partner_id as partner_id ,journal_id as journal_id,'CREDIT' as type FROM account_voucher,account_journal ,res_partner
                WHERE (account_journal.name not like 'CHEQ%' and account_journal.name not like 'TRAITE%') AND account_voucher.state in ('posted')
                AND account_voucher.journal_id=account_journal.id AND account_voucher.type= 'receipt' AND res_partner.id=account_voucher.partner_id
            UNION
            SELECT
                CAST (('7' || account_bank_statement_line.id) AS INTEGER) as id , account_bank_statement_line.id as invoice_voucher_id,
                null as invoice_id, null as voucher_id, account_bank_statement_line.date as date, res_partner.state_id as state_id,
                ('REG:' || account_journal.name) as mouvement, account_bank_statement.state as state, null as debit, account_bank_statement_line.amount as credit,
                account_bank_statement_line.partner_id as partner_id, account_bank_statement_line.journal_id as journal_id,'CREDIT' as type
                FROM account_bank_statement_line, account_bank_statement, account_journal, res_partner
                WHERE account_bank_statement_line.statement_id = account_bank_statement.id AND account_bank_statement_line.journal_id=account_journal.id
                AND account_journal.type='cash' AND account_bank_statement_line.partner_id = res_partner.id and account_bank_statement_line.partner_id is not null
                AND res_partner.customer=True AND account_bank_statement_line.journal_entry_id is not null
                ) as v
                ORDER BY date, invoice_voucher_id
            )   """)
            

class customer_balance(models.Model):
      
    _name='customer.balance'
    _description='CUSTOMER'
    _auto=False    
    _order = "date asc"
    
    solde=fields.Float(string='Solde Cumulatif',readonly=True,digits=dp.get_precision('Account')) 
    solde_commercial=fields.Float(string='Solde Commercial',readonly=True,digits=dp.get_precision('Account'))
    id=fields.Integer(string='id',readonly=True)
    partner_id=fields.Many2one('res.partner',string='Customer',readonly=True)
    journal_id=fields.Many2one('account.journal',string='Journal',readonly=True)
    invoice_voucher_id=fields.Float(string='invoice_voucher_id',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    date=fields.Datetime(string='DATE',readonly=True)
    debit=fields.Float(string='Debit',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='Credit',readonly=True,digits=dp.get_precision('Account'))
    state=fields.Selection([('draft','Draft'),('proforma','Pro-forma'),('proforma2','Pro-forma'),('open','Open'),('paid','Paid'),('unpaid','Unpaid'),('confirmed','Confirmed'),('cancel','Cancelled'),('returned','Returned'),('replaced','Replaced'),('posted','Posted')],string='Status',readonly=True)
    type=fields.Char(string='Type',readonly=True) 
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)
    state_id=fields.Many2one('res.country.state',string='Region',readonly=True)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'customer_balance')
        cr.execute("""
            CREATE OR REPLACE VIEW customer_balance AS (      
            select  *, (COALESCE((debit),0) - COALESCE((credit),0)) as solde_commercial,
            (select COALESCE(sum(debit),0) from customer_account v1 where v1.date <= v.date and v1.partner_id=v.partner_id and v1.type='DEBIT') -
            (select COALESCE(sum(debit),0) from customer_account v1 where v1.invoice_voucher_id > v.invoice_voucher_id and v1.date = v.date and v1.partner_id=v.partner_id
            and v1.type='DEBIT') -
            (select  COALESCE(sum(credit),0) from customer_account v1 where v1.date <= v.date  and v1.partner_id=v.partner_id and v1.type='CREDIT') +
            (select COALESCE(sum(credit),0) from customer_account v1 where v1.invoice_voucher_id > v.invoice_voucher_id and v1.date = v.date and v1.partner_id=v.partner_id
             and v1.type='CREDIT') as solde from customer_account as v
            )""")
            
#: extrait de compte fournisseur

class supplier_account(models.Model):

    _name='supplier.account'
    _auto=False
    _description='ACCOUNT SUPPLIER'

    id=fields.Integer(string='id',readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)
    journal_id=fields.Many2one('account.journal',string='Journal',readonly=True)
    invoice_voucher_id=fields.Float(string='invoice_voucher_id',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    date=fields.Datetime(string='DATE',readonly=True)
    debit=fields.Float(string='Debit',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='Credit',readonly=True,digits=dp.get_precision('Account'))
    state=fields.Selection([('draft','Draft'),('proforma','Pro-forma'),('proforma2','Pro-forma'),('open','Open'),('paid','Paid'),('unpaid','Unpaid'),('confirmed','Confirmed'),('cancel','Cancelled'),('returned','Returned'),('replaced','Replaced'),('posted','Posted')],string='Status',readonly=True)
    type=fields.Char(string='Type',readonly=True)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'supplier_account')
        cr.execute("""
            CREATE OR REPLACE VIEW supplier_account AS (
            SELECT * from (SELECT 
			    CAST (('1' || account_invoice.id) AS INTEGER) as id ,
				account_invoice.id as invoice_voucher_id,
				account_invoice.id as invoice_id,
				null as voucher_id,
				date_invoice as date,
				('Facture No:' || account_invoice.number) as mouvement,
				account_invoice.state as state, 
				cc_amount_total as credit,
				null as debit,
				partner_id as partner_id,
				journal_id as journal_id,
				'CREDIT' as type 
			  FROM 
			      account_invoice
			  WHERE
			      account_invoice.type ='in_invoice'
			      and account_invoice.state in ('paid','open')
		UNION
			SELECT  
			    CAST (('2' || account_voucher.id) AS INTEGER) as id,
			    account_voucher.id as invoice_voucher_id,
			    null as invoice_id,
			    account_voucher.id as voucher_id,
			    account_voucher.date as date,
			    ('REG:' || account_journal.name) as mouvement,
			    account_voucher.state as state,
			    null as credit,
			    cc_amount as debit,
			    partner_id as partner_id,
			    journal_id as journal_id,
			    'DEBIT' as type 
			FROM 
			    account_voucher,
			    account_journal
			WHERE
			    (account_journal.name like 'CHEQ%' or account_journal.name like 'TRAITE%') 
			    and account_voucher.state in ('confirmed','posted','unpaid','returned','replaced') 
			    and account_voucher.type= 'payment' 
			    and account_voucher.journal_id=account_journal.id
		UNION
		      SELECT
			  CAST (('3' || account_invoice.id) AS INTEGER) as id,
			  account_invoice.id as invoice_voucher_id,
			  account_invoice.id as invoice_id,
			  null as voucher_id,
			  date_invoice as date,
			  ('F.Avoir No:' || account_invoice.number) as mouvement,
			  account_invoice.state as state,
			  cc_amount_total*(-1) as credit,
			  null as debit,
			  partner_id as partner_id,
			  journal_id as journal_id,
			  'CREDIT' as type 
		      FROM 
			  account_invoice
		      WHERE 
			  account_invoice.type ='in_refund'
			  and account_invoice.state in ('paid','open')
        UNION
            SELECT
			CAST (('4' || account_voucher.id) AS INTEGER) as id,
			account_voucher.id as invoice_voucher_id,
			null as invoice_id,
			account_voucher.id as voucher_id,
			date_unpaid as date,
			('RETOUR IMPAYES:' || account_journal.name) as mouvement,
			'unpaid' as state, 
			cc_amount as credit,
			null as debit,
			partner_id as partner_id,
			journal_id as journal_id,
			'CREDIT' as type 
		    FROM 
			account_voucher,
			account_journal
		   WHERE
			account_voucher.state in ('unpaid','returned','replaced') 
			and account_voucher.type = 'payment' 
			and account_voucher.journal_id=account_journal.id 
		UNION
		  SELECT
		      CAST (('5' || account_voucher.id) AS INTEGER) as id,
		      account_voucher.id as invoice_voucher_id,
		      null as invoice_id,
		      account_voucher.id as voucher_id,
		      account_voucher.date as date,
		      ('RETOUR IMPAYES:' || account_journal.name) as mouvement,
		      'unpaid' as state,
		      amount as credit,
		      null as debit,
		      partner_id as partner_id,
		      journal_id as journal_id,
		      'CREDIT' as type 
		  FROM 
		      account_voucher,
		      account_journal
		  WHERE 
		      state in ('posted') 
		      and account_voucher.type = 'purchase' 
		      and account_voucher.journal_id=account_journal.id
		UNION
		  SELECT 
		      CAST (('6' || account_voucher.id) AS INTEGER) as id,
		      account_voucher.id as invoice_voucher_id,
		      null as invoice_id,
		      account_voucher.id as voucher_id,
		      account_voucher.date as date,
		      ('REG:' || account_journal.name) as mouvement, 
		      account_voucher.state as state,
		      null as credit, 
		      cc_amount as debit,
		      partner_id as partner_id,
		      journal_id as journal_id,
		      'DEBIT' as type 
		  FROM 
		      account_voucher,
		      account_journal
		  WHERE 
		      (account_journal.name not like 'CHEQ%' and account_journal.name not like 'TRAITE%')
		      and account_voucher.state in ('posted') 
		      and account_voucher.journal_id=account_journal.id 
		      and account_voucher.type= 'payment'
        UNION
           SELECT
                CAST (('7' || account_bank_statement_line.id) AS INTEGER) as id , account_bank_statement_line.id as invoice_voucher_id,
                null as invoice_id, null as voucher_id, account_bank_statement_line.date as date,
                ('REG:' || account_journal.name) as mouvement, account_bank_statement.state as state, null as credit, account_bank_statement_line.amount as debit,
                account_bank_statement_line.partner_id as partner_id, account_bank_statement_line.journal_id as journal_id,'DEBIT' as type
                FROM account_bank_statement_line, account_bank_statement, account_journal, res_partner
                WHERE account_bank_statement_line.statement_id = account_bank_statement.id AND account_bank_statement_line.journal_id=account_journal.id
                AND account_journal.type='cash' AND account_bank_statement_line.partner_id = res_partner.id and account_bank_statement_line.partner_id is not null
                AND res_partner.supplier=True AND account_bank_statement_line.journal_entry_id is not null
                ) as v order by date, invoice_voucher_id
            )""")
            
class supplier_balance(models.Model):
      
    _name='supplier.balance'
    _description='SUPPLIER'
    _auto=False    
    _order = "date asc"
    
    solde=fields.Float(string='Solde Cumulatif',readonly=True) 
    solde_commercial=fields.Float(string='Solde Commercial',readonly=True,digits=dp.get_precision('Account'))
    id=fields.Integer(string='id',readonly=True)
    partner_id=fields.Many2one('res.partner',string='Supplier',readonly=True)
    journal_id=fields.Many2one('account.journal',string='Journal',readonly=True)
    invoice_voucher_id=fields.Float(string='invoice_voucher_id',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    date=fields.Datetime(string='DATE',readonly=True)
    debit=fields.Float(string='Debit',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='Credit',readonly=True,digits=dp.get_precision('Account'))
    state=fields.Selection([('draft','Draft'),('proforma','Pro-forma'),('proforma2','Pro-forma'),('open','Open'),('paid','Paid'),('unpaid','Unpaid'),('confirmed','Confirmed'),('cancel','Cancelled'),('returned','Returned'),('replaced','Replaced'),('posted','Posted')],string='Status',readonly=True)
    type=fields.Char(string='Type',readonly=True) 
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'supplier_balance')
        cr.execute("""
            CREATE OR REPLACE VIEW supplier_balance AS (      
            select  *, (COALESCE((credit),0) - COALESCE((debit),0)) as solde_commercial,
            round(((select COALESCE(sum(credit),0) from supplier_account v1 where v1.date <= v.date and v1.partner_id=v.partner_id and v1.type='CREDIT') -
            (select COALESCE(sum(credit),0) from supplier_account v1 where v1.invoice_voucher_id > v.invoice_voucher_id and v1.date = v.date and v1.partner_id=v.partner_id
            and v1.type='CREDIT') -
            (select  COALESCE(sum(debit),0) from supplier_account v1 where v1.date <= v.date  and v1.partner_id=v.partner_id and v1.type='DEBIT') +
            (select COALESCE(sum(debit),0) from supplier_account v1 where v1.invoice_voucher_id > v.invoice_voucher_id and v1.date = v.date and v1.partner_id=v.partner_id
             and v1.type='DEBIT')),3) as solde from supplier_account as v
            )""")            

class paiement_unpaid(models.Model):
      
    _name = "paiement.unpaid"
    _auto = False
    _description = "PAIEMENT UNPAID"
    
   
             
    id =  fields.Integer('id', readonly=True)
    number =  fields.Char('number', readonly=True)
    amount_total = fields.Float('Total dinars', readonly=True, digits=dp.get_precision('Account'))
    total_unpaid = fields.Float('total unpaid', readonly=True, digits=dp.get_precision('Account'))    
    
           
    def init(self, cr):

        """
            CRM Lead Report
            @param cr: the current row, from the database cursor
        """
        tools.drop_view_if_exists(cr, 'paiement_unpaid')
        cr.execute("""
            CREATE OR REPLACE VIEW paiement_unpaid AS (      
            select i.id as id,i.number as number,i.cc_amount_total as amount_total, COALESCE(sum(avl.amount),0) as total_unpaid
                From account_invoice i
                LEFT OUTER JOIN account_move am ON (i.move_id= am.id)
                LEFT OUTER JOIN account_move_line aml ON (i.move_id=aml.move_id)   
                LEFT OUTER JOIN account_voucher_line avl ON (avl.move_line_id=aml.id)
                LEFT OUTER JOIN account_voucher av ON (av.id=avl.voucher_id)
                LEFT OUTER JOIN account_journal aj ON (aj.id=av.journal_id)


                WHERE i.type in ('out_invoice','out_refund') and i.state not in ('draft','cancel')
                and av.type='receipt' and av.state in ('unpaid')
                and (aj.name like 'CHEQ%') 
                group by 
                i.id
            
            )""")


class paiement_confirmed_unpaid(models.Model):

    _name = "paiement.confirmed.unpaid"
    _auto = False
    _description = "PAIEMENT CONFIRMED UNPAID"



    id =  fields.Integer('id', readonly=True)
    number =  fields.Char('number', readonly=True)
    amount_total = fields.Float('Total dinars', readonly=True, digits=dp.get_precision('Account'))
    total_confirmed_unpaid = fields.Float('total confirmed unpaid', readonly=True, digits=dp.get_precision('Account'))


    def init(self, cr):

        """
            CRM Lead Report
            @param cr: the current row, from the database cursor
        """
        tools.drop_view_if_exists(cr, 'paiement_confirmed_unpaid')
        cr.execute("""
            CREATE OR REPLACE VIEW paiement_confirmed_unpaid AS (
            select i.id as id,
                i.number as number,
                i.cc_amount_total as amount_total,
                COALESCE(sum(avl.amount),0) as total_confirmed_unpaid
                From account_invoice i
                LEFT OUTER JOIN account_move_line aml ON (i.move_id=aml.move_id)
                LEFT OUTER JOIN account_voucher_line avl ON (avl.move_line_id=aml.id)
                LEFT OUTER JOIN account_voucher av ON (av.id=avl.voucher_id)
                LEFT OUTER JOIN account_journal aj ON (aj.id=av.journal_id)

                WHERE i.type in ('out_invoice','out_refund') and i.state not in ('draft','cancel')
                and av.type='receipt' and av.state in ('unpaid','confirmed')
                and (aj.name like 'CHEQ%')
                group by
                i.id

            )""")





class report_invoice_unpaid_avance(models.Model):
    """ les avances non affecte a aucun reglements ou aucune factures      """

    _name='report.invoice.unpaid.avance'
    _auto=False
    partner_id=fields.Many2one('res.partner',string='Customer',readonly=True)
    id=fields.Integer(string='ID',readonly=True)
    date=fields.Date(string='DATE',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    debit=fields.Float(string='DEBIT',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='CREDIT',readonly=True,digits=dp.get_precision('Account'))
    type=fields.Char(string='type',readonly=True)
    type_movment=fields.Char(string='type mouvment',readonly=True)
    state=fields.Char(string='state',readonly=True)
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_invoice_unpaid_avance')
        cr.execute("""
            CREATE OR REPLACE VIEW report_invoice_unpaid_avance AS (

            SELECT
                CAST (('1' || v.id) AS INTEGER) as id,
                v.partner_id as partner_id,
                v.date as date,
                v.id as voucher_id,
                null::integer as invoice_id,
                ('AVANCE DIVERSES ' || v.date) as mouvement,
                0::decimal(16,3) as debit,
                (
                    COALESCE(v.amount,0)
                                +
                    COALESCE((select sum(COALESCE(avl.amount,0))
                    from account_voucher_line avl where v.id=avl.voucher_id  and avl.type='dr'),0)
                                -
                    COALESCE((select sum(COALESCE(av.amount,0)) from account_voucher_line av
                    where v.id=av.voucher_id and av.type='cr'),0)
                )
                -
                (
                    SELECT COALESCE(sum(avll.amount),0) From account_voucher v1, account_move_line aml, account_voucher_line avll
                    WHERE v1.id=avll.voucher_id and avll.move_line_id=aml.id and v.move_id=aml.move_id and v1.type = 'receipt'
                    and v1.state not in ('draft','cancel','returned','replaced','unpaid')
                )

                as credit,
                'CREDIT'::text as type_movment,
                v.type as type,
                v.state as state
                from account_voucher v
                where v.state in ('confirmed','posted') and v.type='receipt')""")

class report_invoice_unpaid_facture(models.Model):
    """ les factures qui ont un solde pas encore payee   (statut = open )  """
    _name='report.invoice.unpaid.facture'
    _auto=False
    partner_id=fields.Many2one('res.partner',string='Customer',readonly=True)
    id=fields.Integer(string='ID',readonly=True)
    date=fields.Date(string='DATE',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    debit=fields.Float(string='DEBIT',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='CREDIT',readonly=True,digits=dp.get_precision('Account'))
    type=fields.Char(string='type',readonly=True)
    type_movment=fields.Char(string='type mouvment',readonly=True)
    state=fields.Char(string='state',readonly=True)
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_invoice_unpaid_facture')
        cr.execute("""
            CREATE OR REPLACE VIEW report_invoice_unpaid_facture AS (

            SELECT
                CAST (('2' || account_invoice.id) AS INTEGER) as id,
                account_invoice.partner_id as partner_id,
                account_invoice.date_invoice as date,
                null::integer as voucher_id,
                account_invoice.id as invoice_id,
                'FACTURE '|| account_invoice.number ||' DT '||account_invoice.cc_amount_total as mouvement,
                ((account_invoice.residual*(account_invoice.cc_amount_total/nullif(account_invoice.amount_total,0)))-COALESCE(u.total_confirmed_unpaid,0))::decimal(16,3) as debit,
                0::decimal(16,3) as credit ,
                'DEBIT'::text as type_movment,
                account_invoice.type as type,
                account_invoice.state as state
                from account_invoice
                LEFT OUTER JOIN paiement_confirmed_unpaid u ON (account_invoice.id=u.id)
                where
                account_invoice.type ='out_invoice'
                and account_invoice.state='open')""")

class report_invoice_unpaid_reg_unpaid(models.Model):

    """ les reglements avec statut unpaid   les impayees (cheque ou traite impaye)"""

    _name='report.invoice.unpaid.reg.unpaid'
    _auto=False
    partner_id=fields.Many2one('res.partner',string='Customer',readonly=True)
    id=fields.Integer(string='ID',readonly=True)
    date=fields.Date(string='DATE',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    debit=fields.Float(string='DEBIT',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='CREDIT',readonly=True,digits=dp.get_precision('Account'))
    type=fields.Char(string='type',readonly=True)
    type_movment=fields.Char(string='type mouvment',readonly=True)
    state=fields.Char(string='state',readonly=True)
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_invoice_unpaid_reg_unpaid')
        cr.execute("""
            CREATE OR REPLACE VIEW report_invoice_unpaid_reg_unpaid AS (
            SELECT
                CAST (('3' || account_voucher.id) AS INTEGER) as id,
                account_voucher.partner_id as partner_id,
                date_unpaid as date,
                account_voucher.id as voucher_id,
                null::integer as invoice_id,
                ('RETOUR IMPAYES:' || account_journal.name) as mouvement,
                cc_amount as debit,0::decimal(16,3) as credit,
                'DEBIT'::text as type_movment,
                account_voucher.type as type,
                account_voucher.state as state from account_voucher,account_journal
                where state in ('unpaid') and account_voucher.type = 'receipt' and account_voucher.journal_id=account_journal.id)""")


class report_invoice_unpaid_recu_unpaid(models.Model):
    """ les recus de vente non encore payee(pas encore affecte a un reglement )     """
    _name='report.invoice.unpaid.recu.unpaid'
    _auto=False

    partner_id=fields.Many2one('res.partner',string='Customer',readonly=True)
    id=fields.Integer(string='ID',readonly=True)
    date=fields.Date(string='DATE',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    debit=fields.Float(string='DEBIT',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='CREDIT',readonly=True,digits=dp.get_precision('Account'))
    type=fields.Char(string='type',readonly=True)
    type_movment=fields.Char(string='type mouvment',readonly=True)
    state=fields.Char(string='state',readonly=True)
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_invoice_unpaid_recu_unpaid')
        cr.execute("""
            CREATE OR REPLACE VIEW report_invoice_unpaid_recu_unpaid AS (
            SELECT
                CAST (('4' || v.id) AS INTEGER) as id,
                v.partner_id as partner_id,
                v.date as date,
                v.id as voucher_id,
                null::integer as invoice_id,
                ('RETOUR IMPAYES:' || aj.name) as mouvement,
                v.amount- ( SELECT COALESCE(sum(avl.amount),0) From account_voucher v1, account_move_line aml, account_voucher_line avl
                WHERE v1.id=avl.voucher_id and avl.move_line_id=aml.id and v.move_id=aml.move_id and v1.type = 'receipt' and v1.state not in ('draft','cancel','returned','replaced','unpaid') ) as debit,
                0::decimal(16,3) as credit,
                'DEBIT'::text as type_movment,
                v.type as type,
                v.state as state
                From account_voucher v, account_journal aj
                WHERE v.journal_id=aj.id and
                v.type = 'sale' and v.state not in ('draft','cancel','returned','replaced','unpaid') )""")


class report_invoice_unpaid_avoir(models.Model):
    """ les avoirs client non encore payee(affecte a un reglement )  statut = open   """

    _name='report.invoice.unpaid.avoir'
    _auto=False
    partner_id=fields.Many2one('res.partner',string='Customer',readonly=True)
    id=fields.Integer(string='ID',readonly=True)
    date=fields.Date(string='DATE',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    debit=fields.Float(string='DEBIT',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='CREDIT',readonly=True,digits=dp.get_precision('Account'))
    type=fields.Char(string='type',readonly=True)
    type_movment=fields.Char(string='type mouvment',readonly=True)
    state=fields.Char(string='state',readonly=True)
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_invoice_unpaid_avoir')
        cr.execute("""
            CREATE OR REPLACE VIEW report_invoice_unpaid_avoir AS (
            SELECT
                CAST (('5' || account_invoice.id) AS INTEGER) as id,
                account_invoice.partner_id as partner_id,
                account_invoice.date_invoice as date,
                null::integer as voucher_id,
                account_invoice.id as invoice_id,
                'F.AVOIR '|| account_invoice.number ||' DT '||account_invoice.cc_amount_total as mouvement,
                ((-1)*((account_invoice.residual*(account_invoice.cc_amount_total/nullif(account_invoice.amount_total,0)))-COALESCE(u.total_confirmed_unpaid,0)))::decimal(16,3) as debit,
                0::decimal(16,3) as credit ,
                'DEBIT'::text as type_movment,
                account_invoice.type as type,
                account_invoice.state as state
                from account_invoice
                LEFT OUTER JOIN paiement_confirmed_unpaid u ON (account_invoice.id=u.id)
                where
                account_invoice.type ='out_refund'
                and account_invoice.state='open')""")

class report_invoice_unpaid(models.Model):

    _name='report.invoice.unpaid'
    _auto=False
 
    partner_id=fields.Many2one('res.partner',string='Customer',readonly=True)
    id=fields.Integer(string='ID',readonly=True)
    date=fields.Date(string='DATE',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    debit=fields.Float(string='DEBIT',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='CREDIT',readonly=True,digits=dp.get_precision('Account'))
    type=fields.Char(string='type',readonly=True)
    type_movment=fields.Char(string='type mouvment',readonly=True)
    state=fields.Char(string='state',readonly=True)
    solde_sum=fields.Float(string='SOLDE',readonly=True,digits=dp.get_precision('Account'))
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_invoice_unpaid')
        cr.execute("""
            CREATE OR REPLACE VIEW report_invoice_unpaid AS ( 
            SELECT * from (

                SELECT id,partner_id,date,mouvement,debit, credit,type,type_movment,state,invoice_id, voucher_id, (debit-credit) as solde_sum from report_invoice_unpaid_avoir where (credit!=0 or debit!=0)
                union
                SELECT id,partner_id,date,mouvement,debit, credit,type,type_movment,state,invoice_id, voucher_id, (debit-credit) as solde_sum from report_invoice_unpaid_avance where (credit!=0 or debit!=0)
                union
                SELECT id,partner_id,date,mouvement,debit, credit,type,type_movment,state,invoice_id, voucher_id, (debit-credit) as solde_sum from report_invoice_unpaid_facture where (credit!=0 or debit!=0)
                union
                SELECT id,partner_id,date,mouvement,debit, credit,type,type_movment,state,invoice_id, voucher_id, (debit-credit) as solde_sum from report_invoice_unpaid_recu_unpaid where (credit!=0 or debit!=0)
                union
                SELECT id,partner_id,date,mouvement,debit, credit,type,type_movment,state,invoice_id, voucher_id, (debit-credit) as solde_sum from report_invoice_unpaid_reg_unpaid where (credit!=0 or debit!=0)

                ) as report_invoice_unpaid order by date, id)""")




class balance_invoice_unpaid(models.Model):

    _name='balance.invoice.unpaid'
    _auto=False
    _order = "date asc"

    @api.one
    def _get_solde(self):
        total=self.solde_sum
        debit=self.debit
        invoice_id = self.invoice_id
        move_line_pool = self.pool.get('account.move.line')
        test=False
        if invoice_id:
            if(invoice_id.amount_total!=invoice_id.residual and invoice_id.residual!=invoice_id.amount_untaxed):
                move_id=invoice_id.move_id
                ids = move_line_pool.search(self._cr, self._uid, [('state','=','valid'), ('account_id.type', 'in', ('payable','receivable')), ('reconcile_id', '=', False), ('move_id', '=', move_id.id)])
                account_move_lines = move_line_pool.browse(self._cr, self._uid, ids)
                for line in account_move_lines:
                    test=True
                    total = reduce(lambda y,t: (t.debit or 0.0) - (t.credit or 0.0) + y, line.reconcile_partial_id.line_partial_ids, 0.0)
                    debit=total
                if test:
                    invoice_confirmed=self.env['paiement.confirmed.unpaid'].search([('id','=',invoice_id.id)])
                    total=total-invoice_confirmed.total_confirmed_unpaid
                    debit=total
        self.solde_calc=total
        self.debit_calc=debit




    partner_id=fields.Many2one('res.partner', string='Customer', readonly=True)
    id=fields.Integer(string='ID',readonly=True)
    date=fields.Date(string='DATE',readonly=True)
    mouvement=fields.Char(string='MOUVEMENT',readonly=True)
    debit=fields.Float(string='DEBIT',readonly=True,digits=dp.get_precision('Account'))
    debit_calc=fields.Float(compute='_get_solde',multi='_get_solde', string='DEBIT',readonly=True,digits=dp.get_precision('Account'))
    credit=fields.Float(string='CREDIT',readonly=True,digits=dp.get_precision('Account'))
    type=fields.Char(string='type',readonly=True)
    state=fields.Char(string='state',readonly=True)
    invoice_id=fields.Many2one('account.invoice',string='Invoice',readonly=True)
    voucher_id=fields.Many2one('account.voucher',string='Voucher',readonly=True)
    solde_sum=fields.Float(string='SOLDE',readonly=True,digits=dp.get_precision('Account'))
    solde_calc=fields.Float(compute='_get_solde', multi='_get_solde',string='SOLDE',readonly=True,digits=dp.get_precision('Account'))


    def init(self, cr):

        tools.drop_view_if_exists(cr, 'balance_invoice_unpaid')
        cr.execute("""
                CREATE OR REPLACE VIEW balance_invoice_unpaid AS (
                select  *
                from report_invoice_unpaid as v
                where credit>=0
                )""")





# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
