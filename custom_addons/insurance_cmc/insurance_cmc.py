# -*- coding: utf-8 -*-

from openerp import models, fields, tools, api
import openerp.addons.decimal_precision as dp


class account_assurance(models.Model):

    _name = 'account.assurance'

    date_from = fields.Date(string="Start Date")
    date_to = fields.Date(string="End Date")
    resident = fields.Selection([('R', 'Resident'),('N', 'Non Resident')], string = 'Resident')



    @api.v7
    def check_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = {}
        data['ids'] = context.get('active_ids', [])
        data['model'] = context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read(cr, uid, ids, ['date_from',  'date_to', 'resident'], context=context)[0]
        used_context = self._build_contexts(cr, uid, ids, data, context=context)
        data['form']['used_context'] = dict(used_context, lang=context.get('lang', 'en_US'))
        return self._print_report(cr, uid, ids, data, context=context)

    @api.v7
    def _build_contexts(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        result = {}
        result['date_from'] = 'date_from' in data['form'] and data['form']['date_from'] or False
        result['date_to'] = 'date_to' in data['form'] and data['form']['date_to'] or False
        result['resident'] = 'resident' in data['form'] and data['form']['resident'] or False
        return result

    @api.v7
    def _print_report(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['date_from','date_to','resident'])[0])
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'recap.facture',
            'datas': data,
        }


    def xls_export(self, cr, uid, ids, context=None):
        data = self.read(cr, uid, ids[0], context=context)
        datas = {
            'report_id': (data.get('report_id') and
                          data['report_id'][0] or None),
            'report_name': (data.get('report_id') and
                            data['report_id'][1] or None),
            'report_design': (data.get('report_xml_id') and
                              data['report_xml_id'][1] or None),
            'ids': context.get('active_ids', []),
            'form': data,
        }

        return {
                    'type': 'ir.actions.report.xml',
                    'report_name': 'recap_facture_xls',
                    'datas': datas,
                }


class paiement_confirmed(models.Model):

    _name = "paiement.confirmed"
    _auto = False
    _description = "PAIEMENT CONFIRMED"


    id = fields.Float(string='Id', readonly=True)
    number = fields.Char(string='Number', readonly=True)
    amount_total = fields.Float(string='Total dinars', readonly=True, digits=dp.get_precision('Account'))
    total_confirmed = fields.Float(string='total confirmed', readonly=True, digits=dp.get_precision('Account'))




    def init(self, cr):

        """
            CRM Lead Report
            @param cr: the current row, from the database cursor
        """
        tools.drop_view_if_exists(cr, 'paiement_confirmed')
        cr.execute("""
            CREATE OR REPLACE VIEW paiement_confirmed AS (
            select i.id as id,i.number as number,i.cc_amount_total as amount_total, COALESCE(sum(avl.amount),0) as total_confirmed
                From account_invoice i
                LEFT OUTER JOIN account_move am ON (i.move_id= am.id)
                LEFT OUTER JOIN account_move_line aml ON (i.move_id=aml.move_id)
                LEFT OUTER JOIN account_voucher_line avl ON (avl.move_line_id=aml.id)
                LEFT OUTER JOIN account_voucher av ON (av.id=avl.voucher_id)
                LEFT OUTER JOIN account_journal aj ON (aj.id=av.journal_id)


                WHERE i.type in ('out_invoice','out_refund') and i.state not in ('draft','cancel')
                and av.type='receipt' and av.state='confirmed'
                and (aj.name like 'CHEQ%' or aj.name like 'TRAITE%')
                group by
                i.id

            )""")


class commercial_balance(models.Model):

    _name = "commercial.balance"
    _auto = False
    _description = "COMMERCIAL BALANCE"



    id = fields.Float(string='Id', readonly=True)
    date =  fields.Date(string='Date', readonly=True)
    date_insured = fields.Date('date insured', readonly=True)
    number =  fields.Char(string='Number', readonly=True)
    type = fields.Char(string='Type', readonly=True)
    state =  fields.Char(string='State', readonly=True)
    partner_id = fields.Many2one("res.partner", 'Partner')
    amount_total = fields.Float(string='Total dinars', readonly=True, digits=dp.get_precision('Account'))
    commercial_residual = fields.Float(string='Commercial Residual ', readonly=True, digits=dp.get_precision('Account'))
    insured = fields.Char('Insured', readonly=True)
    resident = fields.Char('Resident', readonly=True)
    risk_insurance_code = fields.Integer('Insurance Code', readonly=True)

    def init(self, cr):

        """
            CRM Lead Report
            @param cr: the current row, from the database cursor
        """
        tools.drop_view_if_exists(cr, 'commercial_balance')

        cr.execute("""
            CREATE OR REPLACE VIEW commercial_balance AS (      
                select i.id as id,
                i.number as number,
                i.date_invoice as date,
                i.cc_amount_total as amount_total,
                i.partner_id as partner_id,
                i.state as state,
                i.type as type,
                p.resident as resident,
                p.insured as insured, 
                p.risk_insurance_code as risk_insurance_code,
                p.risk_insurance_grant_date as date_insured,
                ((i.residual*(i.cc_amount_total/nullif(i.amount_total,0)))-COALESCE(c.total_confirmed,0))::decimal(16,3) as commercial_residual
                
                from account_invoice i
                
                LEFT OUTER JOIN paiement_confirmed c ON (i.id=c.id)
                LEFT JOIN res_partner p  ON (i.partner_id=p.id)
                where i.type in ('out_invoice','out_refund') and i.state not in ('draft','cancel')
                            
            )""")

