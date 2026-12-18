# coding=utf-8
import time
from openerp import models, fields, api, _

from operator import attrgetter
from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)

class account_invoice(models.Model):
    _inherit = "account.invoice"


    num_import = fields.Char(string='Numero Titre Import', readonly=True, states={'draft':[('readonly',False)]})
   

    @api.multi
    def invoice_validate(self):
        _logger.info('TYPE %s: ', self.type)
        _logger.info('COMPTE %s: ', self.partner_id.property_account_receivable)
        #if self.type=="out_invoice" and self.partner_id.property_account_receivable==225 and not self.num_import:
        raise Warning(_("Erreur \n"
            "Veillez saisir le Numéro du Titre Import "), self.name)

        return super(account_invoice, self).invoice_validate()
