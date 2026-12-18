from openerp import models, fields, api, _
from openerp.osv import osv
import openerp.addons.decimal_precision as dp
from datetime import date, datetime
from openerp.tools.float_utils import float_compare, float_round
from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)


class stock_confirmer_details_items_cmc(models.Model):       
    _inherit='stock.confirmer_details_items_cmc'
    
    
    @api.multi
    def split_quantities(self):
        for det in self:
            if det.quantity>1:
                det.quantity = (det.quantity-1)
                new_id = det.copy(context=self.env.context)
                new_id.quantity = 1
                new_id.packop_id = False
        if self and self[0]:
            return self[0].transfer_id.wizard_view()