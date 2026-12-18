from openerp import api, fields, models, _
import openerp.addons.decimal_precision as dp
from datetime import datetime, date, timedelta
import openerp

class bank_engagment(models.Model):
    _name = 'bank.engagment'
    _description = "Bank Engagment"
    _inherit =["mail.thread"]
    _order = 'sequence, id'

    @api.one
    @api.depends('initial_date', 'due_date')
    def _get_maturity(self):
        self.maturity = (datetime.strptime(self.due_date, '%Y-%m-%d') - datetime.strptime(self.initial_date, '%Y-%m-%d')).days if self.due_date and self.initial_date else None

    @api.one
    @api.depends('amount', 'state')
    def _get_cc_amount(self):
        if self.state in ['draft', 'validated']:
            self.cc_amount = self.amount * self.currency_id.rate_silent

    sequence = fields.Char(string='Number Bank engagment', readonly=True, states={'draft':[('readonly',False)]})
    bank_id = fields.Many2one('res.bank',string='bank' , readonly=True, states={'draft':[('readonly',False)]})
    ccb_number = fields.Many2one('res.partner.bank', required=True,String="bank")
    type_operation = fields.Selection([('financial_export', 'Financial Export'), ('cmt', 'CMT'), ('consolidation', 'Consolidation'),('loan','Loan'),('financial_currency', 'Financial Currency'),('credit_letter', 'credit letter'),('aval', 'AVAL')], string="Type operation", readonly=True, states={'draft':[('readonly',False)]})
    amount = fields.Float(string="Amount",digits=dp.get_precision('Account'), readonly=True, states={'draft':[('readonly',False)]})
    cc_amount = fields.Float(string="CC Amount", digits=dp.get_precision('Account'), compute='_get_cc_amount', store=True)
    reference = fields.Char(string="Reference")
    merchandise =fields.Text(string="Merchandise", readonly=True, states={'draft':[('readonly',False)]})
    currency_id= fields.Many2one('res.currency', string='Currency', readonly=True, states={'draft':[('readonly',False)]})
    beneficiary = fields.Many2one('res.partner', string='Beneficiary', readonly=True, states={'draft':[('readonly',False)]})
    due_date = fields.Date(string="Date due", track_visibility='onchange')
    application_date = fields.Date(string="Date of application", track_visibility='onchange')
    duration = fields.Integer(string="Duration (days)")
    # alarm_ids = fields.Many2many('calendar.alarm', 'calendar_alarm_bank_engagment_rel', string='Reminders', ondelete="restrict", copy=False)
    installment_id = fields.One2many('bank.engagment.installment','bank_engagment_id','Installments', readonly=True, states={'draft':[('readonly',False)]})
    state = fields.Selection([('draft', 'Draft'), ('validated', 'Validated'), ('paid', 'Paid'), ('unpaid', 'Unpaid'), ('renew', 'Renew'), ('cancel', 'Cancel'),], string='Status', track_visibility='onchange', readonly=True, select=True, default='draft')
    initial_date = fields.Date(string="Initial Date")
    maturity = fields.Integer(string="Maturity (days)", compute='_get_maturity')
    payment_date = fields.Date(string="Payment date", readonly=True)
    paid_amount = fields.Float(string="Paid Amount",digits=dp.get_precision('Account'), readonly=True)

    @api.model
    def create(self, vals):
        vals['sequence'] = self.env['ir.sequence'].get('bank.engagment')
        return super(bank_engagment, self).create(vals)

    # @api.multi
    # def engagment_print(self):
    #     assert len(self) == 1, 'This option should only be used for a single id at a time.'
    #     return self.env['report'].get_action(self, 'bank_engagment.report_bank_engagment')

    @api.multi
    def action_cancel(self):
        self.write({'state':'cancel'})

    @api.multi
    def action_validate(self):
        self.write({'state':'validated'})

    # @api.multi
    # def action_paid(self):
    #     self.write({'state':'paid'})

    @api.multi
    def action_unpaid(self):
        self.write({'state': 'unpaid'})

    @api.multi
    def action_renew(self):
        self.write({'state': 'renew'})

    @api.model
    def send_alert(self):
        parameter_obj = self.env['ir.config_parameter']
        param_alert_email_from = parameter_obj.get_param('alert_email_from')
        param_alert_email_to = parameter_obj.get_param('bank_engagment_alert_email_to')
        company_name = "_"
        if param_alert_email_from and param_alert_email_to:
            company_id = self.env['res.company']._company_default_get()
            if company_id:
                company = self.env['res.company'].browse(company_id)
                company_name = company.name

            days_before_due_date = parameter_obj.get_param('bank_engagment_alert_days_before_due_date') if parameter_obj.get_param('bank_engagment_alert_days_before_due_date') else 1

            bank_engagments = self.env['bank.engagment'].search([('due_date','<=',(date.today() + timedelta(days=int(days_before_due_date))).isoformat()), ('state', '=', 'validated')], order='ccb_number, type_operation')
            bank_engagment_ids = []
            if bank_engagments:
                for bank_engagment in bank_engagments:
                    bank_engagment_ids.append(bank_engagment.id)

                ir_actions_report = self.pool.get('ir.actions.report.xml')
                report_ids = ir_actions_report.search(self._cr, self._uid, [('report_name', '=', 'bank.engagment.list.xls')])
                report = ir_actions_report.browse(self._cr, self._uid, report_ids[0])
                data, format = openerp.report.render_report(self._cr, self._uid, bank_engagment_ids, report.report_name, {},
                                                            {'lang': 'fr_FR'})

                file_name = _("bank_engagment_alert_")+str(date.today())+".xls"

                ir_mail_server = self.env['ir.mail_server']
                object = _("[Odoo %s] Deadline alert for bank engagments") % str(company_name)
                message = _("Hello,")
                message += "\n"
                message += _("You will find attached the statement that contains the list of bank engagments whose due date is equal to d-%s.") % str(days_before_due_date)
                msg = ir_mail_server.build_email(param_alert_email_from, [param_alert_email_to], object, message,None,None,False,[(file_name,data)])
                ir_mail_server.send_email(msg)
        return True

class bank_engagment_installment(models.Model):
    _name = 'bank.engagment.installment'
    _order='number'

    number= fields.Integer('Number installment')
    due_date= fields.Date('Due date')
    name= fields.Char('Description',size=64 )
    bank_engagment_id= fields.Many2one('bank.engagment', 'Bank Engagment')
    capital= fields.Float('Capital Installment',digits=dp.get_precision('Account'))
    interest= fields.Float('Interest',digits=dp.get_precision('Account'))
    total= fields.Float('Total',digits=dp.get_precision('Account'))

