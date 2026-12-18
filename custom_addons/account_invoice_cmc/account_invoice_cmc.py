# -*- coding: utf-8 -*-

from openerp import models, fields, api
from openerp.osv import osv
from openerp.tools.translate import _
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp.osv import expression,osv
from dateutil.relativedelta import relativedelta
from datetime import date, timedelta
import openerp

# mapping invoice type to journal type
TYPE2JOURNAL = {
    'out_invoice': 'sale',
    'in_invoice': 'purchase',
    'out_refund': 'sale_refund',
    'in_refund': 'purchase_refund',
}

# mapping invoice type to refund type
TYPE2REFUND = {
    'out_invoice': 'out_refund',        # Customer Invoice
    'in_invoice': 'in_refund',          # Supplier Invoice
    'out_refund': 'out_invoice',        # Customer Refund
    'in_refund': 'in_invoice',          # Supplier Refund
}


class account_bank_statement_line(models.Model):
    _inherit = "account.bank.statement.line"

    val_date = fields.Date('Date value')


class account_invoice(models.Model):
    _inherit = "account.invoice"
    _order = "id desc"
    @api.one
    @api.depends('state')
    def _get_colis_poids_value(self):

        colis = 0
        poids = 0
        for picking in self.picking_ids:
            if picking.nb_colis>0.0:
                colis = colis + picking.nb_colis
            else:
                colis = colis + picking.nb_colis_calculated
            poids = poids + picking.poids_brut_calculated
        self.nb_colis_calculated = colis
        self.poids_brut_calculated = poids

    @api.one
    @api.depends('state')
    def _get_picking_ids(self):
        picking = self.env['stock.picking'].search([('invoice_id', 'in', [self.id])], order='name')
        self.picking_ids = picking.ids
        #self.picking_ids = picking.clear_caches()

    @api.one
    @api.depends('state')
    def get_type_declaration(self):
        picking = self.env['stock.picking'].search([('invoice_id', 'in', [self.id])])
        type_d = False
        if picking:
            if picking[0].type_declaration=='fin_mois':
                type_d = 'Fin du mois'
            elif picking[0].type_declaration=='directe':
                type_d = 'Directe'
            else:
                type_d = picking[0].type_declaration
            self.type_declaration = type_d



    num_ss_cf = fields.Char(string='Number SS ou CF')
    num_ve_ee = fields.Char(string='Number VE ou  EE')
    date_ss = fields.Date(string='Date SS ou CF')
    date_ee = fields.Date(string='Date VE ou EE')
    nb_colis = fields.Float(string='Parcel number', default=0.0)
    poids_brut = fields.Float(string='Wight brut', default=0.0)
    poids_net = fields.Float(string='Wight net', default=0.0)
    nb_colis_calculated = fields.Float(compute='_get_colis_poids_value', string='Parcel calculated', store=False,
                                       readonly=True, multi='_get_colis_poids_value')
    poids_brut_calculated = fields.Float(compute='_get_colis_poids_value', string='Poids calculated', store=False,
                                         readonly=True, multi='_get_colis_poids_value')
    num_archive = fields.Char('Numero archive', readonly=True)
    resident = fields.Selection(related='partner_id.resident', selection=[('R', 'Resident'), ('N', 'Non Resident')],
                                store=False, string='Resident')
    state_id = fields.Many2one(related='partner_id.state_id', readonly=True, store=False, string='State')
    insured = fields.Selection(related='partner_id.insured',
                               selection=[('O', 'Assure'), ('N', 'Non assure'), ('S', 'Suspendu')], string='Insured',
                               store=False)
    customs_code = fields.Char(related='partner_id.customs_code', store=True, string='Customs code')
    picking_ok = fields.Boolean(string='picking_ok', default=0)
    picking_ids = fields.One2many('stock.picking', compute='_get_picking_ids', string='Pickings', store=False)
    received = fields.Boolean(string='Received', default=0)
    payment_term = fields.Many2one('account.payment.term', string='Payment Terms',
                                   readonly=True, states={'draft': [('readonly', False)]},track_visibility='onchange',
                                   help="If you use payment terms, the due date will be computed automatically at the generation "
                                        "of accounting entries. If you keep the payment term and the due date empty, it means direct payment. "
                                        "The payment term may compute several due dates, for example 50% now, 50% in one month.")
    payment_term_transit = fields.Many2one('account.payment.term', string='Payment Terms Transit')
    type_declaration = fields.Char(compute='get_type_declaration',
                                store=True, string='Type de declaration')
    @api.one
    @api.constrains('num_archive')
    def _check_unique_num_archive(self):
        if self.num_archive:
            inv = self.search([('num_archive', '=', self.num_archive)])
            if len(inv) > 1:
                raise ValueError(_("The num_archive must be unique !"))
    
    @api.multi
    def onchange_journal_id(self, journal_id=False):
        if journal_id:
            journal = self.env['account.journal'].browse(journal_id)
            return {
                'value': {
                    'currency_id': journal.company_id.sale_price_currency_id.id,
                    'company_id': journal.company_id.id,
                }
            }
        return {}

    @api.multi
    def onchange_company_id(self, company_id, part_id, type, invoice_line, currency_id):
        # TODO: add the missing context parameter when forward-porting in trunk
        # so we can remove this hack!
        self = self.with_context(self.env['res.users'].context_get())

        values = {}
        domain = {}

        if company_id and part_id and type:
            p = self.env['res.partner'].browse(part_id)
            if p.property_account_payable and p.property_account_receivable and \
                            p.property_account_payable.company_id.id != company_id and \
                            p.property_account_receivable.company_id.id != company_id:
                prop = self.env['ir.property']
                rec_dom = [('name', '=', 'property_account_receivable'), ('company_id', '=', company_id)]
                pay_dom = [('name', '=', 'property_account_payable'), ('company_id', '=', company_id)]
                res_dom = [('res_id', '=', 'res.partner,%s' % part_id)]
                rec_prop = prop.search(rec_dom + res_dom) or prop.search(rec_dom)
                pay_prop = prop.search(pay_dom + res_dom) or prop.search(pay_dom)
                rec_account = rec_prop.get_by_record(rec_prop)
                pay_account = pay_prop.get_by_record(pay_prop)
                if not rec_account and not pay_account:
                    action = self.env.ref('account.action_account_config')
                    msg = _(
                        'Cannot find a chart of accounts for this company, You should configure it. \nPlease go to Account Configuration.')
                    raise RedirectWarning(msg, action.id, _('Go to the configuration panel'))

                if type in ('out_invoice', 'out_refund'):
                    acc_id = rec_account.id
                else:
                    acc_id = pay_account.id
                values = {'account_id': acc_id}

            if self:
                if company_id:
                    for line in self.invoice_line:
                        if not line.account_id:
                            continue
                        if line.account_id.company_id.id == company_id:
                            continue
                        accounts = self.env['account.account'].search(
                            [('name', '=', line.account_id.name), ('company_id', '=', company_id)])
                        if not accounts:
                            action = self.env.ref('account.action_account_config')
                            msg = _(
                                'Cannot find a chart of accounts for this company, You should configure it. \nPlease go to Account Configuration.')
                            raise RedirectWarning(msg, action.id, _('Go to the configuration panel'))
                        line.write({'account_id': accounts[-1].id})
            else:
                for line_cmd in invoice_line or []:
                    if len(line_cmd) >= 3 and isinstance(line_cmd[2], dict):
                        line = self.env['account.account'].browse(line_cmd[2]['account_id'])
                        if line.company_id.id != company_id:
                            raise except_orm(
                                _('Configuration Error!'),
                                _("Invoice line account's company and invoice's company does not match.")
                            )

        if company_id and type:
            journal_type = TYPE2JOURNAL[type]
            journals = self.env['account.journal'].search(
                [('type', '=', journal_type), ('company_id', '=', company_id)])
            if journals:
                values['journal_id'] = journals[0].id
            journal_defaults = self.env['ir.values'].get_defaults_dict('account.invoice', 'type=%s' % type)
            if 'journal_id' in journal_defaults:
                values['journal_id'] = journal_defaults['journal_id']
            if not values.get('journal_id'):
                field_desc = journals.fields_get(['type'])
                type_label = next(t for t, label in field_desc['type']['selection'] if t == journal_type)
                action = self.env.ref('account.action_account_journal_form')
                msg = _(
                    'Cannot find any account journal of type "%s" for this company, You should create one.\n Please go to Journal Configuration') % type_label
                raise RedirectWarning(msg, action.id, _('Go to the configuration panel'))
            domain = {'journal_id': [('id', 'in', journals.ids)]}

        return {'value': values, 'domain': domain}

    @api.one
    @api.constrains('supplier_invoice_number')
    def _check_unique_supplier_invoice_number(self):
        invoice_exist = self.search([('partner_id', '=', self.partner_id.id), ('supplier_invoice_number', '=', self.supplier_invoice_number)])
        if len(invoice_exist) > 1:
            raise ValueError(_("The invoice number must be unique by supplier!"))


    def create(self, cr, uid, vals, context=None):
        invoice_type = None

        if 'inv_type' in context:
            invoice_type = context['inv_type']
        elif 'type' in context:
            invoice_type = context['type']
        elif 'type' in vals:
            invoice_type = vals['type']

        parameter_obj = self.pool.get('ir.config_parameter')
        param_enable_invoice_directe = parameter_obj.get_param(cr, uid, 'enable.invoice.direct')


        if invoice_type == 'out_invoice' and vals['origin'] == False and not param_enable_invoice_directe:
            raise osv.except_osv(_('Invoice creation error!'),_('Each customer invoice must be created from one or more delivery orders.'))

        return super(account_invoice, self).create(cr, uid, vals, context)


    @api.multi
    def invoice_validate(self):
        if self.type == 'in_invoice' and self.account_id.code == '401200' and not self.num_archive:
            self.write({'num_archive' : self.env['ir.sequence'].get('seq.archive.number')})
        return super(account_invoice, self).invoice_validate()


    @api.model
    def send_alert_unpaid_supplier_invoices(self):
        parameter_obj = self.env['ir.config_parameter']
        param_alert_email_from = parameter_obj.get_param('alert_email_from')
        param_alert_local_invoices_email_to = parameter_obj.get_param('open_local_supplier_invoices_alert_email_to')
        param_alert_foreign_invoices_email_to = parameter_obj.get_param('open_foreign_supplier_invoices_alert_email_to')

        company_name = "_"

        company_id = self.env['res.company']._company_default_get()
        if company_id:
            company = self.env['res.company'].browse(company_id)
            company_name = company.name

        days_before_due_date = parameter_obj.get_param(
            'open_supplier_invoices_alert_days_before_due_date') if parameter_obj.get_param(
            'open_supplier_invoices_alert_days_before_due_date') else 1

        # local invoices : account 401100
        if param_alert_email_from and param_alert_local_invoices_email_to:
            invoices = self.env['account.invoice'].search([('date_due','<=',(date.today() + timedelta(days=int(days_before_due_date))).isoformat()), ('state', '=', 'open'), ('type', '=', 'in_invoice'), ('account_id.code', '=', '401100')])
            invoice_ids = []
            if invoices:
                for invoice in invoices:
                    invoice_ids.append(invoice.id)

                ir_actions_report = self.pool.get('ir.actions.report.xml')
                report_ids = ir_actions_report.search(self._cr, self._uid, [('report_name', '=', 'account.invoice.list.xls')])
                report = ir_actions_report.browse(self._cr, self._uid, report_ids[0])
                data, format = openerp.report.render_report(self._cr, self._uid, invoice_ids, report.report_name, {},
                                                            {'lang': 'fr_FR'})

                file_name = _("open_local_supplier_invoices_alert_")+str(date.today())+".xls"

                ir_mail_server = self.env['ir.mail_server']
                object = _("[Odoo %s] Deadline alert for open local supplier invoices") % str(company_name)
                message = _("Hello,")
                message += "\n"
                message += _("You will find attached the statement that contains the list of open local supplier invoices whose due date is less than d-%s.") % str(days_before_due_date)
                msg = ir_mail_server.build_email(param_alert_email_from, [param_alert_local_invoices_email_to], object, message,None,None,False,[(file_name,data)])
                ir_mail_server.send_email(msg)

        # foreign invoices : account 401200
        if param_alert_email_from and param_alert_foreign_invoices_email_to:
            invoices = self.env['account.invoice'].search([('date_due','<=',(date.today() + timedelta(days=int(days_before_due_date))).isoformat()), ('state', '=', 'open'), ('type', '=', 'in_invoice'), ('account_id.code', '=', '401200')])
            invoice_ids = []
            if invoices:
                for invoice in invoices:
                    invoice_ids.append(invoice.id)

                ir_actions_report = self.pool.get('ir.actions.report.xml')
                report_ids = ir_actions_report.search(self._cr, self._uid, [('report_name', '=', 'account.invoice.list.xls')])
                report = ir_actions_report.browse(self._cr, self._uid, report_ids[0])
                data, format = openerp.report.render_report(self._cr, self._uid, invoice_ids, report.report_name, {},
                                                            {'lang': 'fr_FR'})

                file_name = _("open_foreign_supplier_invoices_alert_")+str(date.today())+".xls"

                ir_mail_server = self.env['ir.mail_server']
                object = _("[Odoo %s] Deadline alert for open foreign supplier invoices") % str(company_name)
                message = _("Hello,")
                message += "\n"
                message += _("You will find attached the statement that contains the list of open foreign supplier invoices whose due date is less than d-%s.") % str(days_before_due_date)
                msg = ir_mail_server.build_email(param_alert_email_from, [param_alert_foreign_invoices_email_to], object, message,None,None,False,[(file_name,data)])
                ir_mail_server.send_email(msg)

        return True


    @api.model
    def send_alert_unpaid_customer_invoices(self):
        parameter_obj = self.env['ir.config_parameter']
        param_alert_email_from = parameter_obj.get_param('alert_email_from')
        param_alert_email_to = parameter_obj.get_param('open_customer_invoices_alert_email_to')
        company_name = "_"
        if param_alert_email_to:
            company_id = self.env['res.company']._company_default_get()
            if company_id:
                company = self.env['res.company'].browse(company_id)
                company_name = company.name

            months_before_invoice_date = parameter_obj.get_param('open_customer_invoices_alert_months_before_invoice_date') if parameter_obj.get_param('open_customer_invoices_alert_months_before_invoice_date') else 1

            invoices = self.env['account.invoice'].search([('date_invoice','<',(date.today() - relativedelta(months=int(months_before_invoice_date)))), ('state', '=', 'open'), ('type', '=', 'out_invoice'), ('insured', '=', 'O')])
            invoice_ids = []
            if invoices:
                for invoice in invoices:
                    invoice_ids.append(invoice.id)

                ir_actions_report = self.pool.get('ir.actions.report.xml')
                report_ids = ir_actions_report.search(self._cr, self._uid, [('report_name', '=', 'account.invoice.list.xls')])
                report = ir_actions_report.browse(self._cr, self._uid, report_ids[0])
                data, format = openerp.report.render_report(self._cr, self._uid, invoice_ids, report.report_name, {},
                                                            {'lang': 'fr_FR'})

                file_name = _("open_customer_invoices_alert_")+str(date.today())+".xls"

                ir_mail_server = self.env['ir.mail_server']
                object = _("[Odoo %s] Alert for open invoices aged %s months and over for insured clients") % (str(company_name), str(months_before_invoice_date))
                message = _("Hello,")
                message += "\n"
                message += _("You will find attached the statement that contains the list of open invoices aged %s months and over (since the invoice date) for insured clients.") % str(months_before_invoice_date)
                msg = ir_mail_server.build_email(param_alert_email_from, [param_alert_email_to], object, message,None,None,False,[(file_name,data)])
                ir_mail_server.send_email(msg)

        return True


    @api.multi
    def send_mail_BL_with_invoice_customer_cancel(self):
        parameter_obj = self.env['ir.config_parameter']
        param_alert_email_from = parameter_obj.get_param('alert_email_from')
        param_alert_email_to = parameter_obj.get_param('open_customer_invoices_alert_email_to')
        if param_alert_email_to:
            invoices = self.env['account.invoice'].search([('state', '=', 'cancel'), ('type', '=', 'out_invoice'),('date_invoice','>',(date.today() + relativedelta(months=-12)))])
            if invoices:
                ir_mail_server = self.env['ir.mail_server']
                object = _("[Odoo %s] Alert for list of BL with invoice customer cancel")
                message = _("Hello,")
                message += "\n"
                message += _(("the list of BL with invoice customer cancel:"))
                for invoice in invoices:
                    if invoice.picking_ids:
                        for picking in invoice.picking_ids:
                            message += _(("%s")%picking.name+(","))

                msg = ir_mail_server.build_email(param_alert_email_from, [param_alert_email_to], object,
                                                 message, None, None, False)
                ir_mail_server.send_email(msg)
        return True

    @api.multi
    def unlink(self):
        for invoice in self:
            if invoice.state not in ('draft', 'cancel'):
                raise Warning(
                    _('You cannot delete an invoice which is not draft or cancelled. You should refund it instead.'))
            elif invoice.internal_number:
                raise Warning(_(
                    'You cannot delete an invoice after it has been validated (and received a number).  You can set it back to "Draft" state and modify its content, then re-confirm it.'))
        return super(account_invoice, self).unlink()


class stock_picking(models.Model):
    _inherit = "stock.picking"

    invoice_id = fields.Many2one('account.invoice', string='Invoice', readonly=True)
    date_invoice = fields.Date(related='invoice_id.date_invoice', readonly=True, string='Date Invoice')


    def _get_invoice_vals(self, cr, uid, key, inv_type, journal_id, move, context=None):
        if context is None:
            context = {}
        partner, currency_id, company_id= key
        if inv_type in ('out_invoice', 'out_refund'):
            account_id = partner.property_account_receivable.id
            payment_term = partner.property_payment_term.id or False
        else:
            account_id = partner.property_account_payable.id
            payment_term = partner.property_supplier_payment_term.id or False
        return {
            'origin': move.picking_id.name,
            'date_invoice': context.get('date_inv', False),
            'partner_id': partner.id,
            'account_id': account_id,
            'payment_term': payment_term,
            'type': inv_type,
            'fiscal_position': partner.property_account_position.id,
            'company_id': company_id,
            'currency_id': currency_id,
            'journal_id': journal_id,
        } 
    def _invoice_create_line(self, cr, uid, moves, journal_id, inv_type='out_invoice', context=None):
        invoice_obj = self.pool.get('account.invoice')
        move_obj = self.pool.get('stock.move')
        picking_obj = self.pool.get('stock.picking')
        invoices = {}
        is_extra_move, extra_move_tax = move_obj._get_moves_taxes(cr, uid, moves, inv_type, context=context)
        product_price_unit = {}
        for move in moves:
            company = move.company_id
            origin = move.picking_id.name
            partner, user_id, currency_id = move_obj._get_master_data(cr, uid, move, company, context=context)

            key = (partner, currency_id, company.id)
            invoice_vals = self._get_invoice_vals(cr, uid, key, inv_type, journal_id, move, context=context)

            if key not in invoices:
                # Get account and payment terms
                invoice_id = self._create_invoice_from_picking(cr, uid, move.picking_id, invoice_vals, context=context)
                invoice = invoice_obj.browse(cr, uid, [invoice_id], context=context)
                invoice.write({'picking_ok': True})
                invoices[key] = invoice_id
                picking_obj.write(cr, uid, move.picking_id.id, {'invoice_id': invoice_id}, context=context)
            else:
                invoice = invoice_obj.browse(cr, uid, invoices[key], context=context)
                merge_vals = {}
                if not invoice.origin or invoice_vals['origin'] not in invoice.origin.split(', '):
                    invoice_origin = filter(None, [invoice.origin, invoice_vals['origin']])
                    merge_vals['origin'] = ', '.join(invoice_origin)
                    #added
                    invoice.write({'origin': ', '.join(invoice_origin),'picking_ok': True})
                if invoice_vals.get('name', False) and (not invoice.name or invoice_vals['name'] not in invoice.name.split(', ')):
                    invoice_name = filter(None, [invoice.name, invoice_vals['name']])
                    merge_vals['name'] = ', '.join(invoice_name)
                if merge_vals:
                    invoice.write(merge_vals)
                #added     
                picking_obj.write(cr, uid, move.picking_id.id, {'invoice_id': invoice.id}, context=context)
                
            invoice_line_vals = move_obj._get_invoice_line_vals(cr, uid, move, partner, inv_type, context=context)
            invoice_line_vals['invoice_id'] = invoices[key]
            invoice_line_vals['origin'] = origin
            if not is_extra_move[move.id]:
                product_price_unit[invoice_line_vals['product_id'], invoice_line_vals['uos_id']] = invoice_line_vals['price_unit']
            if is_extra_move[move.id] and (invoice_line_vals['product_id'], invoice_line_vals['uos_id']) in product_price_unit:
                invoice_line_vals['price_unit'] = product_price_unit[invoice_line_vals['product_id'], invoice_line_vals['uos_id']]
            if is_extra_move[move.id]:
                desc = (inv_type in ('out_invoice', 'out_refund') and move.product_id.product_tmpl_id.description_sale) or \
                    (inv_type in ('in_invoice','in_refund') and move.product_id.product_tmpl_id.description_purchase)
                invoice_line_vals['name'] += ' ' + desc if desc else ''
                if extra_move_tax[move.picking_id, move.product_id]:
                    invoice_line_vals['invoice_line_tax_id'] = extra_move_tax[move.picking_id, move.product_id]
                #the default product taxes
                elif (0, move.product_id) in extra_move_tax:
                    invoice_line_vals['invoice_line_tax_id'] = extra_move_tax[0, move.product_id]

            invoice_line_id=move_obj._create_invoice_line_from_vals(cr, uid, move, invoice_line_vals, context=context)
            move_obj.write(cr, uid, move.id, {'invoice_state': 'invoiced'}, context=context)
            move_obj.write(cr,uid,move.id,{'invoice_line_id' : invoice_line_id}, context=context)
            
            
                
        invoice_obj.button_compute(cr, uid, invoices.values(), context=context, set_total=(inv_type in ('in_invoice', 'in_refund')))
        return invoices.values()
 
    

class stock_invoice_onshipping(osv.osv_memory):
    _inherit = "stock.invoice.onshipping"

    @api.multi
    def onchange_journal_id(self, journal_id=False):
        if journal_id:
            journal = self.env['account.journal'].browse(journal_id)
            return {
                'value': {
                    'currency_id': journal.company_id.sale_price_currency_id.id,
                    'company_id': journal.company_id.id,
                }
            }
        return {}

    def view_init(self, cr, uid, fields_list, context=None):
        if context is None:
            context = {}
        res = super(stock_invoice_onshipping, self).view_init(cr, uid, fields_list, context=context)
        pick_obj = self.pool.get('stock.picking')
        count = 0
        count1 = 0
        partner = ''
        active_ids = context.get('active_ids',[])
        for pick in pick_obj.browse(cr, uid, active_ids, context=context):
            if pick.invoice_state != '2binvoiced':
                count += 1
            if pick.picking_type_id.code == 'outgoing' and pick.partner_id.customer == False:
                count1 += 1
                partner = partner + pick.partner_id.name + ' '
        if len(active_ids) == count:
            raise osv.except_osv(_('Warning!'), _('None of these picking lists require invoicing.'))
        if count1 != 0:
            raise osv.except_osv(_('These picking lists contains a partner who is not a customer.!'), _(partner))
        return res

    _defaults = {

        'group':True,
    }
    
    
class account_invoice_report(models.Model):
    _inherit = 'account.invoice.report'
   
    invoice_id = fields.Many2one('account.invoice', 'Invoice', help="Invoice")
    

    def _select(self):
        return  super(account_invoice_report, self)._select() + ", sub.invoice_id as invoice_id"

    def _sub_select(self):
        return  super(account_invoice_report, self)._sub_select() + ", ai.id as invoice_id"

    def _group_by(self):
        return super(account_invoice_report, self)._group_by() + ", ai.id"    


class stock_move(osv.osv):
    _inherit = 'stock.move'

    def _create_invoice_line_from_vals(self, cr, uid, move, invoice_line_vals, context=None):
        if move.purchase_line_id:
            invoice_line_vals['purchase_line_id'] = move.purchase_line_id.id
            invoice_line_vals['account_analytic_id'] = move.purchase_line_id.account_analytic_id.id or False
        invoice_line_id = self.pool.get('account.invoice.line').create(cr, uid, invoice_line_vals, context=context)
        if context.get('inv_type') in ('in_invoice', 'in_refund') and move.purchase_line_id:
            purchase_line = move.purchase_line_id
            self.pool.get('purchase.order.line').write(cr, uid, [purchase_line.id], {
                'invoice_lines': [(4, invoice_line_id)]
            }, context=context)
            self.pool.get('purchase.order').write(cr, uid, [purchase_line.order_id.id], {
                'invoice_ids': [(4, invoice_line_vals['invoice_id'])],
            })
            purchase_line_obj = self.pool.get('purchase.order.line')
            purchase_obj = self.pool.get('purchase.order')
            invoice_line_obj = self.pool.get('account.invoice.line')
            purchase_id = move.purchase_line_id.order_id.id
            purchase_line_ids = purchase_line_obj.search(cr, uid, [('order_id', '=', purchase_id), ('invoice_lines', '=', False), '|', ('product_id', '=', False), ('product_id.type', '=', 'service')], context=context)
            if purchase_line_ids:
                inv_lines = []
                for po_line in purchase_line_obj.browse(cr, uid, purchase_line_ids, context=context):
                    acc_id = purchase_obj._choose_account_from_po_line(cr, uid, po_line, context=context)
                    inv_line_data = purchase_obj._prepare_inv_line(cr, uid, acc_id, po_line, context=context)
                    inv_line_id = invoice_line_obj.create(cr, uid, inv_line_data, context=context)
                    inv_lines.append(inv_line_id)
                    po_line.write({'invoice_lines': [(4, inv_line_id)]})
                invoice_line_obj.write(cr, uid, inv_lines, {'invoice_id': invoice_line_vals['invoice_id']}, context=context)
        return invoice_line_id