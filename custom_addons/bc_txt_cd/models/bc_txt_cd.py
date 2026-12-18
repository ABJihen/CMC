# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
import base64
import time
import re
from datetime import datetime, date
import openerp.addons.decimal_precision as dp
from openerp.osv import expression,osv



class BcVoucher(models.Model):
    _name = 'bc.voucher'

    name = fields.Char(string='name')
    first_number = fields.Integer(string="First N:")
    last_number = fields.Integer(string="Last N:")
    receipt_date = fields.Date("Receipt date")
    bc_signed_ids = fields.One2many('bc.signed', 'bc_voucher_id', string="Bc signed")
    company_id = fields.Many2one('res.company', string='Company', change_default=True,
                                 required=True, readonly=True,
                                 default=lambda self: self.env['res.company']._company_default_get('bc.voucher'))

    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].get('bc.voucher')
        return super(BcVoucher, self).create(vals)

    @api.multi
    def action_generate_bc(self):
        i = self.first_number
        while i <= self.last_number:
            bc = self.env['bc.signed'].search([('bc_voucher_id', '=', self.id), ('number', '=', i)])
            if not bc:
                vals = {
                    'bc_voucher_id': self.id,
                    'number': i,
                }
                self.env['bc.signed'].create(vals)
            i = i+1


class BcSigned(models.Model):
    _name = 'bc.signed'

    name = fields.Char(string='name')
    number = fields.Integer(string="Num")
    date_bc = fields.Date(string="Date Bc")
    observation = fields.Text(string="Observation")
    bc_voucher_id = fields.Many2one('bc.voucher', string="Bc Voucher")
    partner_id = fields.Many2one('res.partner', string="Supplier", domain=[('supplier', '=', True)])
    quarter_id = fields.Many2one('bc.quarter', string="Quarter")
    invoices_ids = fields.Many2many('account.invoice', 'bc_signed_invoice_rel',  'bc_signed_id', 'invoice_id', string='Invoices')
    company_id = fields.Many2one('res.company', string='Company', change_default=True,
                                 required=True, readonly=True,
                                 default=lambda self: self.env['res.company']._company_default_get('bc.signed'))
    yearly = fields.Boolean("Yearly",default=False)

    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].get('bc.txt')
        return super(BcSigned, self).create(vals)


class BcQuarter(models.Model):
    _name = 'bc.quarter'

    name = fields.Char(string='name')
    txt_filename = fields.Char(string="File name", readonly=True)
    txt_binary = fields.Binary(string="File", readonly=True)
    quarter = fields.Selection([('T1', 'T1'), ('T2', 'T2'), ('T3', 'T3'), ('T4', 'T4')], string='Quarter', required=True,)
    start_date = fields.Date(string="Start Date Bc", required=True,)
    end_date = fields.Date(string="End Date Bc", required=True,)
    tva_inv = fields.Float(string="TVA", required=True,default=19.0)
    amount_ht = fields.Float(string="Amount HT", readonly=True, digits=dp.get_precision('Account'))
    amount_tax = fields.Float(string="Amount Tax", readonly=True, digits=dp.get_precision('Account'))
    bc_number = fields.Integer(string="BC Num", readonly=True)
    inv_number = fields.Integer(string="Inv Num", readonly=True)
    bc_signed_ids = fields.One2many('bc.signed', 'quarter_id', string="Bc signed")
    company_id = fields.Many2one('res.company', string='Company', change_default=True,
                                 required=True, readonly=True,
                                 default=lambda self:self.env['res.company']._company_default_get('bc.quarter'))

    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].get('quarter.txt')
        return super(BcQuarter, self).create(vals)


    def _make_BCDDEB(self, company):
        tva = company.vat.strip()
        tva = tva.replace("/", "")
        num = re.findall('\d+', tva)
        tva = tva.replace(str(num[0]), "")
        fiscal_year = datetime.strptime(self.start_date, "%Y-%m-%d").strftime('%Y')

        EF00 = 'EF'
        EF01 = str(num[0]).zfill(7)
        EF02 = tva[0].ljust(1, ' ')
        EF03 = tva[2].ljust(1, ' ')
        EF04 = '000'
        EF05 = fiscal_year.ljust(4, ' ')
        EF06 = self.quarter.ljust(2, ' ')
        EF07 = unicode(str(company.name), "utf-8").ljust(40, ' ')
        EF08 = unicode(str(company.activity), "utf-8").ljust(40, ' ')
        EF09 = unicode(str(company.state_id.name), "utf-8").ljust(40, ' ')
        EF10 = unicode(str(company.street), "utf-8").ljust(72, ' ')
        EF11 = '0000'
        EF12 = str(company.zip).zfill(4)
        BCDDEB = EF00 + EF01 + EF02 + EF03 + EF04 + EF05 + EF06 + EF07 + EF08 + EF09 + EF10 + EF11 + EF12 + '\n'
        return BCDDEB

    def _make_BCDDET(self, company, bc_ids, i):
        tva = company.vat.strip()
        tva = tva.replace("/", "")
        num = re.findall('\d+', tva)
        tva = tva.replace(str(num[0]), "")
        amount_untaxed_tot = 0.000
        amount_tax_susp_tot = 0.000
        fiscal_year = datetime.strptime(self.start_date, "%Y-%m-%d").strftime('%Y')
        BCDDET=''
        #i = 0
        j = 0
        k = 0
        for bc in bc_ids:
            date_bc = (time.strftime('%d%m%Y', time.strptime(bc.date_bc, "%Y-%m-%d")))
            #invoices = self.env['bc.signed.invoice.rel'].search([('bc_signed_id','=', bc.id)])
            for invoice in bc.invoices_ids:
                amount_tax_sus = round((invoice.amount_untaxed * self.tva_inv)/100, 3)
                date_inv = (time.strftime('%d%m%Y', time.strptime(invoice.date_invoice, "%Y-%m-%d")))
                amount_untaxed = int(invoice.amount_untaxed * 1000)
                amount_tax_susp = int(amount_tax_sus * 1000)
                # amount_untaxed = str(invoice.amount_untaxed).replace(",", "")
                # amount_tax_susp = str(amount_tax_sus).replace(",", "")
                # amount_untaxed = str(amount_untaxed).replace(".", "")
                # amount_tax_susp = str(amount_tax_susp).replace(".", "")
                object = bc.observation and bc.observation or ''
                tax_number = invoice.partner_id.tax_number if invoice.partner_id.tax_number else ''
                tax_number = tax_number.replace("/", "")
                tax_number = tax_number.replace(" ", "")
                partner_name=invoice.partner_id.name
                if len(partner_name) > 40:
                    partner_name=partner_name[0:39] + "."

                DF00 = 'DF'
                DF01 = str(num[0]).zfill(7)
                DF02 = tva[0].ljust(1, ' ')
                DF03 = tva[2].ljust(1, ' ')
                DF04 = '000'
                DF05 = fiscal_year.ljust(4, ' ')
                DF06 = self.quarter.ljust(2, ' ')
                DF07 = str(i).zfill(6)
                DF08 = company.partner_id.autorisation and company.partner_id.autorisation.ljust(30, ' ') or ('   ').ljust(30, ' ')
                DF09 = str(bc.number).zfill(13)
                DF10 = str(date_bc).zfill(8)
                DF11 = str(tax_number).ljust(13, ' ')
                DF12 = unicode(str(partner_name), "utf-8").ljust(40, ' ')
                DF13 = unicode(str(invoice.supplier_invoice_number), "utf-8").ljust(30, ' ')
                DF14 = str(date_inv).zfill(8)
                DF15 = str(amount_untaxed).zfill(15)
                DF16 = str(amount_tax_susp).zfill(15)
                DF17 = '<'
                DF18 = unicode(str(object), "utf-8").ljust(320, ' ')
                DF19 = '/>'
                BCDDET = BCDDET + DF00 + DF01 + DF02 + DF03 + DF04 + DF05 + DF06 + DF07 + DF08 + DF09 + DF10 + DF11 + DF12 + DF13 + DF14 \
                    + DF15 + DF16 + DF17 + DF18 + DF19 + '\n'

                j = j + 1
                amount_untaxed_tot = amount_untaxed_tot + invoice.amount_untaxed
                amount_tax_susp_tot = amount_tax_susp_tot + round((invoice.amount_untaxed * self.tva_inv)/100, 3)
                i = i + 1
            k = k + 1
            bc.write({'quarter_id': self.id})
        return BCDDET, k, j, amount_untaxed_tot, amount_tax_susp_tot,i

    def _make_BCDFIN(self, company, nb_bc, tot_ht, tot_tva):
        tva = company.vat.strip()
        tva = tva.replace("/", "")
        num = re.findall('\d+', tva)
        tva = tva.replace(str(num[0]), "")
        fiscal_year = datetime.strptime(self.start_date, "%Y-%m-%d").strftime('%Y')

        TF00 = 'TF'
        TF01 = str(num[0]).zfill(7)
        TF02 = tva[0].ljust(1, ' ')
        TF03 = tva[2].ljust(1, ' ')
        TF04 = '000'
        TF05 = fiscal_year.ljust(4, ' ')
        TF06 = self.quarter.ljust(2, ' ')
        TF07 = str(nb_bc).zfill(6)
        TF08 = ' '.ljust(142, ' ')
        TF09 = str(int(tot_ht * 1000)).zfill(15)
        TF10 = str(int(tot_tva * 1000)).zfill(15)

        BCDFIN = TF00 + TF01 + TF02 + TF03 + TF04 + TF05 + TF06 + TF07 + TF08 + TF09 + TF10 + '\n'
        return BCDFIN

    @api.multi
    def action_generate_file(self):
        if self.start_date and self.end_date:
            bc_ids1 = self.env['bc.signed'].search([('date_bc', '>=', self.start_date), ('date_bc', '<=', self.end_date),('yearly','=',False)])
        fiscal_year = datetime.strptime(self.start_date, "%Y-%m-%d").strftime('%Y')

        name = 'BCD_' + str(self.quarter) + '_' + str(fiscal_year[2:4])
        BCDDEB = self._make_BCDDEB(self.company_id,)
        i = 0
        BCDDET1, nb_bc1, nb_inv1, tot_ht1, tot_tva1, i = self._make_BCDDET(self.company_id, bc_ids1, i)
        BCDDET2 = ''
        nb_bc2 = 0
        nb_inv2 = 0
        tot_ht2 = 0
        tot_tva2 = 0
        if self.quarter == 'T4':
            bc_ids2 = self.env['bc.signed'].search([('date_bc', '>=', date(int(datetime.strptime(self.start_date, "%Y-%m-%d").strftime('%Y')), 1, 1)),('yearly','=',True)])
            BCDDET2, nb_bc2, nb_inv2, tot_ht2, tot_tva2,i = self._make_BCDDET(self.company_id, bc_ids2, i)

        nb_bc = nb_bc1 + nb_bc2
        tot_ht = tot_ht1 + tot_ht2
        tot_tva = tot_tva1 + tot_tva2
        BCDDET = BCDDET1 + BCDDET2
        nb_inv = nb_inv1 + nb_inv2

        BCDFIN = self._make_BCDFIN(self.company_id, nb_bc, tot_ht, tot_tva)
        content = BCDDEB + BCDDET + BCDFIN
        self.write({
                'txt_filename': name,
                'txt_binary': base64.encodestring(content.encode("utf-8")),
                'amount_ht': tot_ht,
                'amount_tax': tot_tva,
                'bc_number': nb_bc,
                'inv_number': nb_inv
            })

    @api.multi
    def action_test_bc(self):
        message = _(" ")
        invalidChars = ["é", "è", "à", "ç", "*", "+", "-", "_", "/", "\n"]
        for bc_signed_id in self.bc_signed_ids:
            for obs in bc_signed_id.observation:
                for i in range(len(obs)):
                    if obs[i] in invalidChars:
                        message = message + _(" invalid field observation: ") + str(bc_signed_id.name) + _("\n")
            for partner in bc_signed_id.partner_id:
                tax_number= partner.tax_number
                tax_number = tax_number.replace("/", "")
                tax_number = tax_number.replace(" ", "")
                if tax_number:
                    if len(tax_number) != 13:
                        message = message + _("invalid vat for the partner: ") + str(bc_signed_id.partner_id.name)  + _(" in BC: ") + str(bc_signed_id.name) + _("\n")
                else :
                    message = message + _("vat non-exist for the partner: ") + str(bc_signed_id.partner_id.name) + _(" in BC: ") + str(bc_signed_id.name) + _("\n")
            for invoices in bc_signed_id.invoices_ids:
                for inv_ref in invoices.supplier_invoice_number:
                    invalidChars_ref = ["é", "è", "à", "ç"]
                    for i in range(len(inv_ref)):
                        if inv_ref[i] in invalidChars_ref:
                            message = message + _(" invalid supplier invoice number: ") + str(bc_signed_id.name)  + _("\n")
        
        raise osv.except_osv(_('Alert!'), _(
                         'test finished ') +_('\n %s ' % (message)))




class bc_signed_invoice_rel(models.Model):
    _name = 'bc.signed.invoice.rel'

    invoice_id = fields.Many2one('account.invoice', string="Invoice")
    bc_signed_id = fields.Many2one('bc.signed', string="Bc signed")


class AccountInvoice(models.Model):
    _inherit = 'account.invoice'

    bc_signed_ids = fields.Many2many('bc.signed', 'bc_signed_invoice_rel', 'invoice_id', 'bc_signed_id', string='Bc Signed')
    purchase_suspension = fields.Boolean('Purchase Suspension ')

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    purchase_suspension = fields.Boolean('Purchase Suspension ')

class res_company(models.Model):
    _inherit = 'res.company'

    activity = fields.Char(string='Activity')
