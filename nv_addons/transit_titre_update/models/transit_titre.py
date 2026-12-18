from openerp import api, fields, models, _
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp.osv import osv


import logging
_logger = logging.getLogger(__name__)



class transit_titre(models.Model):
    _name = 'transit.titre'
    _inherit =["transit.titre"]

    @api.one
    def _calc_amount_used(self, ):
        amount_used=0
        #_logger.info("invoices: %s", self.currency_id)
        #_logger.info("invoices: %s", self.env.user.company_id.currency_id)
        if self.currency_id!=self.env.user.company_id.currency_id:
            sqlstr = """
                        SELECT SUM(CASE WHEN inv.type= 'out_invoice' THEN (inv.amount_total - inv.residual)
                                    ELSE -1*(inv.amount_total - inv.residual)
                                    END)
                        FROM account_invoice inv
                        WHERE transit_titre_id = %s
                    """
            self._cr.execute(sqlstr, (self.id,))
            amount_used=self._cr.fetchone()[0]
        else:
            sqlstr = """
                        SELECT SUM(CASE WHEN inv.type= 'out_invoice' THEN (inv.cc_amount_total - round(inv.residual*sale_rate, 3))
                                ELSE -1*(inv.cc_amount_total - round(inv.residual*(inv.cc_amount_total/inv.amount_total), 3))
                                END)
                        FROM account_invoice inv
                        WHERE transit_titre_id = %s
                    """
            self._cr.execute(sqlstr, (self.id,))
            amount_used=self._cr.fetchone()[0]
        #_logger.info("USED: %s", amount_used)
        self.amount_used = amount_used
        
    @api.multi
    def action_validate(self):
        invoices = self.env['account.invoice'].search([('sale_declaration_id','=',self.sale_declaration_id.id),
                                                      ('transit_titre_id','=',False)
                                                    ])
        
        #_logger.info("invoices: %s", invoices)
        '''for invoice in invoices:
            invoice.write({'sale_declaration_id':False})

        for inv in self.invoices_ids:
            inv.write({'sale_declaration_id':self.sale_declaration_id.id})'''
        self.write({'state':'validated'})




