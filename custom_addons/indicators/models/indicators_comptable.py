from openerp import models, tools, fields, api, _

from datetime import datetime, date
import openerp.addons.decimal_precision as dp


class turnover_insurance(models.TransientModel):
    _name = 'turnover.insurance'
    _description = 'Turnover insurance'

    partner_id = fields.Many2one('res.partner', string='Partner')
    charge_of_recovery = fields.Many2one('res.users', string='Charge of recovery')
    state_id = fields.Many2one('res.country.state', string='State')

    @api.multi
    def action_open_window(self):
        domain = []
        if (self.charge_of_recovery):
            domain.append(('charge_of_recovery', '=', self.charge_of_recovery.id))
        if (self.state_id):
            domain.append(('state_id', '=', self.state_id.id))
        if (self.partner_id):
            domain.append(('partner_id', '=', self.partner_id.id))

        return {
            'name': _('Indicator turnover insurance'),
            'view_type': 'form',
            'view_mode': 'tree',
            'res_model': 'indicator.turnover.insurance',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu',
            'view_id': False,
            'search_view_id': False,
        }

class indicator_turnover_insurance(models.Model):
    _name = "indicator.turnover.insurance"
    _description = "Indicator turnover insurance"
    _auto = False

    @api.one       
    def _compute_solde(self):
        datas = {}
        datas['date_account'] = date.today()
        self.solde = self.partner_id._get_compte_customer(datas) if self.partner_id else None
         
    @api.one       
    def _compute_solde_1(self):
        datas = {}
        datas['date_account'] = str((date.today().year)-1) + '-12-31'
        self.solde_1 = self.partner_id._get_compte_customer(datas) if self.partner_id else None


    id = fields.Integer('ID')
    name = fields.Char('Name')
    partner_id = fields.Many2one('res.partner', string='Partner')
    charge_of_recovery = fields.Many2one('res.users', string='Charge of recovery')
    state_id = fields.Many2one('res.country.state', string='State')
    turnover = fields.Float('Turnover N',digits=dp.get_precision('Account'))
    turnover_1 = fields.Float('Turnover N-1',digits=dp.get_precision('Account'))
    turnover_2 = fields.Float('Turnover N-2',digits=dp.get_precision('Account'))
    solde = fields.Float('Solde', digits=dp.get_precision('Account'), compute='_compute_solde')
    solde_1 = fields.Float('Solde 31/12/N-1',digits=dp.get_precision('Account'), compute='_compute_solde_1')
    risk_insurance_code = fields.Integer('Insurance code')
    insurance_credit_limit = fields.Float('Limit credit insurance',digits=dp.get_precision('Account'))
    company_credit_limit = fields.Float('limit credit company',digits=dp.get_precision('Account'))
    property_payment_term = fields.Char('Payment term')


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'indicator_turnover_insurance')
        cr.execute("""
           CREATE OR REPLACE view indicator_turnover_insurance AS (
                SELECT
                        p.id as id,
                        p.name as name,
                        p.id as partner_id,
                        p.charge_of_recovery as charge_of_recovery,
                        p.state_id as state_id,
                        (select sum(cc_turnover) from report_month_turnover
                                                   where (select extract('year' from date)) = (select extract('year' from current_date))
                                                   and partner_id = p.id) as turnover,
                        (select sum(cc_turnover) from report_month_turnover
                                                   where (select extract('year' from date)) = (select extract('year' from current_date)-1)
                                                   and partner_id = p.id) as turnover_1,
                        (select sum(cc_turnover) from report_month_turnover
                                                   where (select extract('year' from date)) = (select extract('year' from current_date)-2)
                                                   and partner_id = p.id) as turnover_2,
                        p.risk_insurance_code as risk_insurance_code,
                        p.insurance_credit_limit as insurance_credit_limit,
                        p.company_credit_limit as company_credit_limit,
                        (select a.name from ir_property ir, account_payment_term a
                                                    where p.id=CAST(coalesce((substring(ir.res_id FROM '[0-9]+')), '0') AS integer)
                                                    and a.id=CAST(coalesce((substring(ir.value_reference FROM '[0-9]+')), '0') AS integer)
                                                    and ir.name ='property_payment_term') as property_payment_term
                    FROM
                        res_partner p
                    WHERE
                        p.customer = True
                    GROUP BY
                        p.name,
                        p.id

               )
        """)

class invoice_echu(models.TransientModel):
    _name = 'invoice.echu'
    _description = 'Indicator Invoice Echu'

    partner_id = fields.Many2one('res.partner', string='Partner')
    charge_of_recovery = fields.Many2one('res.users', string='Charge of recovery')
    state_id = fields.Many2one('res.country.state', string='State')

    @api.multi
    def action_open_window(self):
        domain = []
        if (self.charge_of_recovery):
            domain.append(('charge_of_recovery', '=', self.charge_of_recovery.id))
        if (self.state_id):
            domain.append(('state_id', '=', self.state_id.id))
        if (self.partner_id):
            domain.append(('partner_id', '=', self.partner_id.id))

        return {
            'name': _('Indicator Invoice Echu'),
            'view_type': 'form',
            'view_mode': 'tree',
            'res_model': 'indicator.invoice.echu',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu',
            'view_id': False,
            'search_view_id': False,
        }

class indicator_invoice_echu(models.Model):
    _name = "indicator.invoice.echu"
    _description = "Indicator Invoice Echu"
    _auto = False

    id = fields.Integer('ID')
    name = fields.Char('Name')
    partner_id = fields.Many2one('res.partner', string='Partner')
    charge_of_recovery= fields.Many2one('res.users', string='Charge of recovery')
    state_id = fields.Many2one('res.country.state', string='State')
    property_payment_term = fields.Char('Payment term')
    solde_commercial = fields.Float('Solde Commercial', digits=dp.get_precision('Account'))
    due_0_30 = fields.Float('Due (0_30)',digits=dp.get_precision('Account'))
    due_30_60 = fields.Float('Due (30_60)', digits=dp.get_precision('Account'))
    due_60_90 = fields.Float('Due (60_90)', digits=dp.get_precision('Account'))
    due_90_180 = fields.Float('Due (90_180)', digits=dp.get_precision('Account'))
    due_180_360 = fields.Float('Due (180_360)', digits=dp.get_precision('Account'))
    due_360_540 = fields.Float('Due (360_540)', digits=dp.get_precision('Account'))
    due_sup_540 = fields.Float('Due (>540)', digits=dp.get_precision('Account'))
    due_in_0_30 = fields.Float('Due in (0_30)', digits=dp.get_precision('Account'))
    due_in_30_60 = fields.Float('Due in (30_60)', digits=dp.get_precision('Account'))
    due_in_60_90 = fields.Float('Due in (60_90)', digits=dp.get_precision('Account'))
    due_in_sup_90 = fields.Float('Due in (>90)', digits=dp.get_precision('Account'))

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'indicator_invoice_echu')
        cr.execute("""
           CREATE OR REPLACE view indicator_invoice_echu AS (
                SELECT
                        p.id as id,
                        p.name as name,
                        p.id as partner_id,
                        p.charge_of_recovery as charge_of_recovery,
                        p.state_id as state_id,
                        (select a.name from ir_property ir, account_payment_term a
                                                      where p.id=CAST(coalesce((substring(ir.res_id FROM '[0-9]+')), '0') AS integer)
                                                      and a.id=CAST(coalesce((substring(ir.value_reference FROM '[0-9]+')), '0') AS integer)
                                                      and ir.name ='property_payment_term') as property_payment_term,
                        (select (COALESCE(sum(debit),0)- COALESCE(sum(credit),0)) from customer_balance
                                                      where partner_id = p.id) as solde_commercial,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where ((select current_date)-a.date_due) <= 30
                                                      and ((select current_date)-a.date_due) >= 0
                                                      and a.partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_0_30,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where ((select current_date)-a.date_due) <= 60
                                                      and ((select current_date)-a.date_due) > 30
                                                      and partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_30_60,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where ((select current_date)-a.date_due) <= 90
                                                      and ((select current_date)-a.date_due) > 60
                                                      and a.partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_60_90,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where ((select current_date)-a.date_due) <= 180
                                                      and ((select current_date)-a.date_due) > 90
                                                      and partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_90_180,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where ((select current_date)-a.date_due) <= 360
                                                      and ((select current_date)-a.date_due) > 180
                                                      and a.partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_180_360,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where ((select current_date)-a.date_due) <= 540
                                                      and ((select current_date)-a.date_due) > 360
                                                      and a.partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_360_540,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where ((select current_date)-a.date_due) > 540
                                                      and a.partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_sup_540,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where (a.date_due - (select current_date)) <= 30
                                                      and (a.date_due - (select current_date)) > 0
                                                      and a.partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_in_0_30,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where (a.date_due - (select current_date)) <= 60
                                                      and (a.date_due - (select current_date)) > 30
                                                      and partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_in_30_60,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where (a.date_due - (select current_date)) <= 90
                                                      and (a.date_due - (select current_date)) > 60
                                                      and a.partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_in_60_90,
                        (select COALESCE(sum(a.residual * a.sale_rate),0) - COALESCE(sum(c.total_confirmed_unpaid),0) from account_invoice a
                                                      LEFT JOIN paiement_confirmed_unpaid c on c.id = a.id
                                                      where (a.date_due - (select current_date)) > 90
                                                      and a.partner_id = p.id
                                                      and a.type = 'out_invoice'
                                                      and a.state not in ('draft', 'cancel')) as due_in_sup_90
                    FROM
                        res_partner p
                    WHERE
                        p.customer = True
                    GROUP BY
                        p.id

               )
        """)