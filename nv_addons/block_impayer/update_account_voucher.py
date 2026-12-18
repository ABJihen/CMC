# -*- coding: utf-8 -*-
from openerp import models, api
from openerp.exceptions import Warning

class AccountVoucher(models.Model):
    _inherit = 'account.voucher'
    
   

    @api.multi
    def action_block_c5(self):
        for voucher in self:
            if not voucher.partner_id:
                raise Warning(u"Aucun partenaire lié à ce voucher.")

            voucher.partner_id.write({
                'classification': 'c5'
            })
        raise Warning(u"✅ Client bloqué avec succès (C5).")

       


