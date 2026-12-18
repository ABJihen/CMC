from openerp import api, fields, models, _
from openerp.exceptions import except_orm, Warning, RedirectWarning


class transit_titre(models.Model):
    _name = 'transit.titre'
    _description = "Transit titre"
    _inherit =["mail.thread"]
    _order = 'name DESC'

    @api.one
    def _calc_amount_used(self, ):
        amount_used=0
        sqlstr = """
                    SELECT SUM(inv.amount_total - inv.residual)                       
                    FROM account_invoice inv
                    WHERE transit_titre_id = %s
                """
        self._cr.execute(sqlstr, (self.id,))
        self.amount_used = self._cr.fetchall()[0][0]


    @api.one
    def _calc_amount_rest(self, ):
        self.amount_rest = self.amount - self.amount_used



    name = fields.Integer("Titre number", required=True, readonly=True, states={'draft': [('readonly', False)]})
    domicilation_date =fields.Date("Domiciliation date", required=True, readonly=True, states={'draft': [('readonly', False)]})
    validity_date =fields.Date("Validity date", required=True, readonly=True, states={'draft': [('readonly', False)]})
    amount = fields.Float("Amount", required=True, readonly=True, states={'draft': [('readonly', False)]})
    amount_used = fields.Float("Amount used", compute="_calc_amount_used")
    amount_rest = fields.Float("Amount rest", compute="_calc_amount_rest")
    currency_id = fields.Many2one("res.currency",string="Currency", required=True, readonly=True, states={'draft': [('readonly', False)]})
    state_id = fields.Many2one("res.country.state", 'State', required=False, readonly=True, states={'draft': [('readonly', False)]})
    resident = fields.Selection([('R', 'Resident'),('N', 'Non Resident')], string='Resident', select=True, required=True, readonly=True, states={'draft': [('readonly', False)]})
    type_declaration = fields.Selection([('fin_mois', 'Fin du mois'),('directe', 'Directe')], string='Type de declaration',  select=True, required=True, readonly=True, states={'draft': [('readonly', False)]})
    date_invoice_from = fields.Date("Invoice Date From", required=True, readonly=True, states={'draft': [('readonly', False)]})
    date_invoice_to = fields.Date("Invoice Date To", required=True, readonly=True, states={'draft': [('readonly', False)]})
    invoices_ids = fields.One2many("account.invoice","transit_titre_id",string="Invoices", readonly=True, states={'draft': [('readonly', False)]})
    state = fields.Selection([('draft', 'Draft'), ('validated', 'Validated'),], string='Status', readonly=True, select=True, default='draft')
    invoice_without_BL = fields.Boolean(string='Invoice without BL')
    partner_id=fields.Many2one('res.partner', string='Client')
    bank_domicilation_id = fields.Many2one('res.bank', string='Bank', readonly=True,
                                       states={'draft': [('readonly', False)]})

    @api.multi
    def action_select_invoice(self):
        if self.invoice_without_BL == True:
            if (self.partner_id):
                sqlstr = """select account_invoice.id
                                              from account_invoice,res_partner
                                              where account_invoice.partner_id = res_partner.id
                                              and res_partner.id = %s
                                              and res_partner.resident = %s
                                              and (account_invoice.state='open' or account_invoice.state='paid')
                                              and account_invoice.date_invoice >= %s
                                              and account_invoice.date_invoice <= %s
                         """
                self._cr.execute(sqlstr, (self.partner_id.id, self.resident, self.date_invoice_from, self.date_invoice_to))
            else:
                if (self.state_id):
                    sqlstr = """select account_invoice.id
                                                  from account_invoice,res_partner
                                                  where account_invoice.partner_id = res_partner.id
                                                  and res_partner.state_id = %s
                                                  and res_partner.resident = %s
                                                  and (account_invoice.state='open' or account_invoice.state='paid')
                                                  and account_invoice.date_invoice >= %s
                                                  and account_invoice.date_invoice <= %s
                             """
                    self._cr.execute(sqlstr, (self.state_id.id, self.resident, self.date_invoice_from, self.date_invoice_to))
                else:
                    sqlstr = """select account_invoice.id
                                                  from account_invoice,res_partner
                                                  where account_invoice.partner_id = res_partner.id
                                                  and res_partner.resident = %s
                                                  and (account_invoice.state='open' or account_invoice.state='paid')
                                                  and account_invoice.date_invoice >= %s
                                                  and account_invoice.date_invoice <= %s
                             """
                    self._cr.execute(sqlstr, ( self.resident, self.date_invoice_from, self.date_invoice_to))
            for r in self._cr.fetchall():
                inv = self.env['account.invoice'].browse(r[0])
                if not inv.picking_ids:
                    inv.write({'transit_titre_id': self.id,
                           'sale_declaration_id': self.sale_declaration_id.id})

        else:
            if (self.partner_id):
                sqlstr =  sqlstr="""select account_invoice.id
                          from account_invoice,res_partner
                          where account_invoice.partner_id = res_partner.id
                                and res_partner.id = %s
                                and res_partner.resident = %s
                                and account_invoice.id in (select distinct(stock_picking.invoice_id)
                                                           from stock_picking, account_invoice
                                                           where stock_picking.type_declaration=%s
                                                           and stock_picking.invoice_id= account_invoice.id
                                                           and account_invoice.date_invoice >= %s
                                                           and account_invoice.date_invoice <= %s
                                                           and account_invoice.type in ('out_invoice','out_refund')
                                                           and account_invoice.transit_titre_id is null
                                                           and (account_invoice.state='open' or account_invoice.state='paid'))
                      """
                self._cr.execute(sqlstr,(self.partner_id.id,self.resident,self.type_declaration,self.date_invoice_from,self.date_invoice_to))
    
            else:
                if (self.state_id):
                    sqlstr="""select account_invoice.id
                          from account_invoice,res_partner
                          where account_invoice.partner_id = res_partner.id
                                and res_partner.state_id = %s
                                and res_partner.resident = %s
                                and account_invoice.id in (select distinct(stock_picking.invoice_id)
                                                           from stock_picking, account_invoice
                                                           where stock_picking.type_declaration=%s
                                                           and stock_picking.invoice_id= account_invoice.id
                                                           and account_invoice.date_invoice >= %s
                                                           and account_invoice.date_invoice <= %s
                                                           and account_invoice.type in ('out_invoice','out_refund')
                                                           and account_invoice.transit_titre_id is null
                                                           and (account_invoice.state='open' or account_invoice.state='paid'))
                      """
                    self._cr.execute(sqlstr,(self.state_id.id,self.resident,self.type_declaration,self.date_invoice_from,self.date_invoice_to))
    
                else:
                    sqlstr = """select account_invoice.id
                                      from account_invoice,res_partner
                                      where account_invoice.partner_id = res_partner.id                                    
                                            and res_partner.resident = %s
                                            and account_invoice.id in (select distinct(stock_picking.invoice_id)
                                                                       from stock_picking, account_invoice
                                                                       where stock_picking.type_declaration=%s
                                                                       and stock_picking.invoice_id= account_invoice.id
                                                                       and account_invoice.date_invoice >= %s
                                                                       and account_invoice.date_invoice <= %s
                                                                       and account_invoice.type in ('out_invoice','out_refund')
                                                                       and account_invoice.transit_titre_id is null
                                                                       and (account_invoice.state='open' or account_invoice.state='paid'))
                                  """
                    self._cr.execute(sqlstr, (self.resident, self.type_declaration, self.date_invoice_from, self.date_invoice_to))

            for r in self._cr.fetchall():
                inv=self.env['account.invoice'].browse(r[0])
                inv.write({'transit_titre_id': self.id,
                           'sale_declaration_id': self.sale_declaration_id.id })










    @api.multi
    def action_validate(self):
        for inv in self.invoices_ids:
            inv.write({'sale_declaration_id':self.sale_declaration_id.id})
        self.write({'state':'validated'})



class account_invoice(models.Model):
    _inherit = 'account.invoice'


    @api.one
    def _calc_total(self, ):
        if self.type in ('in_invoice','out_invoice'):
            self.total = self.amount_total
            self.cc_total = self.cc_amount_total
        if self.type in ('in_refund','out_refund'):
            self.total = -1*self.amount_total
            self.cc_total = -1*self.cc_amount_total


    transit_titre_id = fields.Many2one('transit.titre', string="Transit titre")
    total = fields.Float("Total Facture", compute="_calc_total")
    cc_total = fields.Float("Total Facture", compute="_calc_total")

    @api.multi
    def disable(self):
        if self.transit_titre_id.state=='draft':
            self.write({'transit_titre_id': None})
        else:
            raise except_orm(_('User Error!'),
                        _('You cannot cancel an invoice on validated titre.'))

        return True

class account_voucher_line(models.Model):
    _inherit = 'account.voucher.line'

    @api.one
    def _get_transit_titre_id(self):
        move_line = self.move_line_id or False
        inv=False

        if move_line:
            move=move_line.move_id
            inv=self.env['account.invoice'].search([('move_id','=',move.id)])
        if not inv:
            self.transit_titre_id = None
        else:
            self.transit_titre_id= inv.transit_titre_id

    transit_titre_id= fields.Many2one('transit.titre', string= "Transit titre", compute='_get_transit_titre_id', store=False,)