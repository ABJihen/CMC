from openerp import api, fields, models, _
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp.osv import osv
import datetime

import logging
_logger = logging.getLogger(__name__)


class transit_titre_cancel_reason(models.Model):
    _name = 'transit.titre.cancel.reason'
    
    reason = fields.Char('Reason')
    titre_id= fields.Many2one('transit.titre', 'Titre')

    @api.multi
    def cancel_titre(self):      
        #_logger.info("TITRE %s", self.titre_id)
        #_logger.info("REASON %s", self.reason)
        
        self.titre_id.reason=self.reason
        self.titre_id.action_cancel()
        
        
class transit_titre(models.Model):
    _name = 'transit.titre'
    _inherit =["transit.titre"]
    _order = 'domicilation_date DESC'
        
    @api.onchange('partner_id')
    def change_resident(self):
        if self.partner_id:
            self.resident=self.partner_id.resident
            
            
    @api.multi
    def cancel_titre(self):      
        view = self.env.ref('transit_titre_update_bis.view_titre_cancel_reason')
        wiz = self.env['transit.titre.cancel.reason'].create({'titre_id': self.id})
        # TDE FIXME: a return in a loop, what a good idea. Really.
        return {
                'name': _('Cancel Titre'),
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'transit.titre.cancel.reason',
                'views': [(view.id, 'form')],
                'view_id': view.id,
                'target': 'new',
                'res_id': wiz.id,
                'context': self.env.context,
            }
    
    @api.multi
    def action_cancel(self):
        parameter_obj = self.env['ir.config_parameter']
        param_email_to = parameter_obj.get_param('titre_alert_email_to')  
        param_email_cc = parameter_obj.get_param('titre_alert_email_cc')       
        send_email = self.env.ref('transit_titre_update_bis.titre_mail_template')
        message = _("Cancellation Title sent by email to: %s") % (param_email_to)
        if self.invoices_ids:
            for inv in self.invoices_ids:
                if not self.origin:
                    self.origin=inv.number
                else:
                    self.origin=self.origin+', '+inv.number
                inv.write({'sale_declaration_id':False,'transit_titre_id':False})
            '''send_mail'''
            if self.resident=='N':
                self.send_request_mail(self, self.name, self.partner_id.name, self.bank_domicilation_id.name, self.domicilation_date, 
                                       self.amount, self.currency_id.symbol, self.create_uid.name, self.reason,param_email_to,
                                       param_email_cc,send_email, message)
        
        self.write({'state':'cancelled'})
        
    @api.model
    def create(self, vals): 
        parameter_obj = self.env['ir.config_parameter']
        param_email_to = parameter_obj.get_param('cr_titre_alert_email_to')  
        param_email_cc = parameter_obj.get_param('cr_titre_alert_email_cc')       
        send_email = self.env.ref('transit_titre_update_bis.cr_titre_mail_template') 
        message = _("Title Creation sent by email to: %s") % (param_email_to)        
        res=super(transit_titre, self).create(vals) 
        partner = self.env['res.partner'].browse(vals['partner_id']) 
        currency = self.env['res.currency'].browse(vals['currency_id'])  
        #res.write({'sequence': 1})
        if 'resident' in vals and vals['resident']=='N':
            self.send_request_mail(res, vals['name'], partner.name, partner.bank_domicilation_id.name, vals['domicilation_date'], 
                                   vals['amount'], currency.symbol, self.env.user.name, False,
                                   param_email_to,param_email_cc,send_email,message)

        return res
    
       
    def send_request_mail(self, res, titre, partner, bank, date, amount, currency, user, reason,param_email_to,param_email_cc,send_email, message):
        #env = api.Environment(self._cr, 1, {}) 
        
        
        company_id = self.env['res.company']._company_default_get()
        if company_id:
            company = self.env['res.company'].browse(company_id)
            company_name = company.name
        
        email_context = {
            'email_to': param_email_to or '',
            'email_cc': param_email_cc or '',
            'titre': titre,
            'user': user,
            'partner': partner,
            'bank': bank,
            'date': datetime.datetime.strptime(date, '%Y-%m-%d').strftime("%d-%m-%Y"),
            'amount': amount,
            'currency': currency,
            'reason': reason,
            'company_name': company_name,
                        
        }
        if send_email:
            send_email.with_context(email_context).send_mail(res.id, force_send=True, raise_exception=True)
            
            res.message_post(body=message)
        return True

    @api.multi
    def action_select_invoice(self):
        if self.is_region == False:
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
                    sqlstr="""select account_invoice.id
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
        else:
            if self.invoice_without_BL == True:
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
                

    resident = resident = fields.Selection([('R', 'Resident'),('N', 'Non Resident')], string='Resident', select=True, required=True, readonly=True, states={'draft': [('readonly', False)]})
    state = fields.Selection([('draft', 'Draft'), ('validated', 'Validated'), ('cancelled', 'Cancelled'),], string='Status', readonly=True, select=True, default='draft')
    origin = fields.Char('Origins')
    reason = fields.Char('Reason')
    is_region = fields.Boolean('With State')
