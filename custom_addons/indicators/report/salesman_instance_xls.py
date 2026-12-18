
try:
    import xlwt
except:
    xlwt = None

from openerp.addons.report_xls.report_xls import report_xls
from openerp.tools.translate import _
from openerp import api

class salesman_instance_xls(report_xls):

    def generate_xls_report(self, _p, _xs, data, objects, wb):
        datas = data['form'][0]
        env = api.Environment(self.cr, 1, {})
        if datas['salesman']:
            salesmans = env['res.partner'].browse([datas['salesman'][0]])
        stock_moves = env['stock.move'].search([('picking_id.backorder_id', '!=', False),('picking_id.picking_type_code','=','outgoing'),('state', 'not in', ('cancel', 'done'))])

        for salesman in salesmans:
            report_name = salesman.name
            ws = wb.add_sheet(report_name[:31])
            ws.panes_frozen = True
            ws.remove_splits = True

            ws.portrait = 0  # Landscape
            ws.fit_width_to_pages = 1
            row_pos = 1

            # set print header/footer
            ws.header_str = self.xls_headers['standard']
            ws.footer_str = self.xls_footers['standard']

            # Title
            cell_style = xlwt.easyxf('font: bold true, height 200;' + _xs['bottom']+ _xs['fill_blue'])

            c_specs = [('report_name', 4, 0, 'text', "Instances ")]
            row_data = self.xls_row_template(c_specs, ['report_name'])
            row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=cell_style)
            row_pos += 1

            # Column headers
            rh_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
            rh_cell_style = xlwt.easyxf(rh_cell_format)
            rh_cell_style_center = xlwt.easyxf(rh_cell_format + _xs['center'])
            rh_cell_fill_style_left = xlwt.easyxf(rh_cell_format + _xs['left'])
            valu_cell_format = _xs['borders_all']
            value_cell_style = xlwt.easyxf(valu_cell_format)
            decimal_format = '0.000'
            valu_cell_style_center = xlwt.easyxf(valu_cell_format + _xs['center'],num_format_str=decimal_format)
            valu_cell_style_left = xlwt.easyxf(valu_cell_format + _xs['left'], num_format_str=decimal_format)
            lf_cell_format = _xs['bold'] + _xs['borders_all']
            rh_cell_style_left = xlwt.easyxf(lf_cell_format + _xs['left'])

            #list column
            c_specs=[]
            c_specs.append(('ref', 1, 20, 'text', _('Reference'), None, rh_cell_fill_style_left))
            c_specs.append(('class', 1, 20, 'text', _('Classe'), None, rh_cell_style_center))
            c_specs.append(('categ', 1, 30, 'text', _('Categorie'), None, rh_cell_style_center))
            c_specs.append(('frs', 1, 30, 'text', _('Fournisseur'), None, rh_cell_style_center))
            c_specs.append(('app', 1, 20, 'text', _('Appro'), None, rh_cell_style_center))
            c_specs.append(('artcode', 1, 30, 'text', _('Code Article'), None, rh_cell_style_center))
            c_specs.append(('artname', 1, 50, 'text', _('Designation Article'), None, rh_cell_style_center))
            c_specs.append(('clt', 1, 40, 'text', _('Client'), None, rh_cell_style_center))
            c_specs.append(('com', 1, 20, 'text', _('Commercial'), None, rh_cell_style_center))
            c_specs.append(('dt', 1, 20, 'text', _('Date'), None, rh_cell_style_center))
            c_specs.append(('qtcmd', 1, 20, 'text', _(' Quantite commandee '), None, rh_cell_style_center))
            c_specs.append(('qtliv', 1, 20, 'text', _(' Quantite livree '), None, rh_cell_style_center))
            c_specs.append(('rest', 1, 20, 'text', _('Reste'), None, rh_cell_style_center))

            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rh_cell_style,set_column_size=True)
            ws.set_horz_split_pos(row_pos)
            #ligne
            for move in stock_moves:
                if move.salesman_id.id == salesman.id:
                    c_specs=[]
                    c_specs.append(('ref' + str(move.id), 1, 20, 'text', move.picking_id.name, None, rh_cell_style_left))
                    c_specs.append(('class' + str(move.id), 1, 20, 'text', move.classe.name, None, valu_cell_style_left))
                    c_specs.append(('categ' + str(move.id), 1, 30, 'text', move.categ_id.name, None, valu_cell_style_left))
                    c_specs.append(('frs' + str(move.id), 1, 30, 'text', move.supplier_id.name, None, valu_cell_style_left))
                    c_specs.append(('app' + str(move.id), 1, 20, 'text', move.contact_id.name, None, valu_cell_style_left))
                    c_specs.append(('artcode'+str(move.id), 1, 30, 'text', move.product_id.default_code, None, valu_cell_style_left))
                    c_specs.append(('artname' + str(move.id), 1, 50, 'text', move.product_id.name, None, valu_cell_style_left))
                    c_specs.append(('clt'+str(move.id), 1, 40, 'text', move.partner.name, None, valu_cell_style_left))
                    c_specs.append(('com'+str(move.id), 1, 20, 'text', move.salesman_id.name, None, valu_cell_style_left))
                    c_specs.append(('dt'+str(move.id), 1, 20, 'text', move.date, None, valu_cell_style_left))
                    c_specs.append(('qtcmd' + str(move.id), 1, 20, 'number', move.product_uom_qty_sale, None, valu_cell_style_center))
                    c_specs.append(('qtliv' + str(move.id), 1, 20, 'number', move.product_deliver_qty, None, valu_cell_style_center))
                    c_specs.append(('rest' + str(move.id), 1, 20, 'number', move.product_qty, None, valu_cell_style_center))

                    row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
                    row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=value_cell_style,set_column_size=True)
                    ws.set_horz_split_pos(row_pos)


salesman_instance_xls('report.indicators.salesman_instance_xls', 'stock.move')





