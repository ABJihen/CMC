# -*- coding: utf-8 -*-
from tempfile import TemporaryFile
from openerp import models, fields, api, _
import base64
import csv
from openerp.exceptions import except_orm, Warning, RedirectWarning
import openerp.addons.decimal_precision as dp
import logging
_logger = logging.getLogger(__name__)

class stock_picking(models.Model):
    _inherit = "stock.picking"

    

    @api.cr_uid_ids_context
    def action_confirm_qty(self, cr, uid, picking, context=None):
        msg =''
        trouve=False
        if not context:
            context = {}
            
        parameter_obj = self.pool['ir.config_parameter']
        param_class = parameter_obj.get_param(cr, uid, 'classes_controle').split(",")
        #_logger.info('param_class: %s', param_class)
        
        pick=self.pool['stock.picking'].browse(cr, uid,picking[0], context=context)
        if pick.picking_type_code == 'incoming' and 'return' not in pick.name:
            for move in pick.move_lines:
                #_logger.info('move.product_id.classe.name: %s', move.product_id.classe.name)
                if move.product_id.classe.name in param_class and  (not move.product_id.image_small or move.product_id.weight_net <= 0):
                    trouve =1
                    if move.product_id.classe.name in param_class and move.product_id.image_small and move.product_id.weight_net <= 0:
                        msg=msg + _("Produit: ") + str(move.product_id.default_code) + _(" poids non defini \n")
                    if move.product_id.classe.name in param_class and not move.product_id.image_small and move.product_id.weight_net > 0:
                        msg=msg + _("Produit: ") + str(move.product_id.default_code) + _(" photos non definie \n")
                    if move.product_id.classe.name in param_class and not move.product_id.image_small and move.product_id.weight_net <= 0:
                        msg=msg + _("Produit: ") + str(move.product_id.default_code) + _(" poids et photos non definies \n")
            
            if trouve==1:     
                raise except_orm(_('Invalid action !'), _('%s .' % (msg)))
        
        context.update({
            'active_model': self._name,
            'active_ids': picking,
            'active_id': len(picking) and picking[0] or False
        })

        created_id = self.pool['stock.confirmer_details_cmc'].create(cr, uid, {'picking_id': len(picking) and picking[0] or False}, context)
        return self.pool['stock.confirmer_details_cmc'].wizard_view(cr, uid, created_id, context)

    