"""Danh mục Phòng: dùng bảng Treeview chung như Sinh viên và Vi phạm."""
import tkinter as tk
from tkinter import ttk, messagebox

from thuc_the.ky_tuc_xa import Phong, ToaNha
from .danh_muc_co_so import ManHinhDanhMucCoSo
from ..dung_chung.ho_tro import gan_goi_y_combobox


class ManHinhPhong(ManHinhDanhMucCoSo):
    LOAI = Phong
    TIEU_DE = 'Quản lý phòng'
    MO_TA = 'Xem, tìm kiếm và cập nhật thông tin phòng.'
    CO_LUU_TRU = True
    TRUONG = ['ma', 'ten', 'suc_chua', 'gia_phong', 'toa_nha', 'tang']
    BAT_BUOC = ['ten', 'suc_chua', 'gia_phong', 'toa_nha', 'tang']
    TRUONG_CHI_DOC_KHI_SUA = {'toa_nha', 'tang'}

    def cau_hinh_form(self, form, o_nhap, du_lieu):
        super().cau_hinh_form(form, o_nhap, du_lieu)
        # Khi thêm phòng, tự điền sức chứa mặc định từ cấu hình.
        if du_lieu or 'suc_chua' not in o_nhap:
            return
        try:
            cfg = self.app.dieu_phoi.doc_cau_hinh()
            suc_chua = (cfg.get('SUC_CHUA_PHONG_MAC_DINH',
                                cfg.get('suc_chua_phong_mac_dinh'))
                        if isinstance(cfg, dict) else cfg.SUC_CHUA_PHONG_MAC_DINH)
            if suc_chua is not None:
                o = o_nhap['suc_chua']
                o.delete(0, tk.END)
                o.insert(0, str(suc_chua))
        except Exception as exc:
            messagebox.showwarning('Không thể đọc cấu hình', str(exc),
                                   parent=form.winfo_toplevel())

    def tao_o_nhap(self, parent, truong, gia_tri):
        if truong != 'toa_nha':
            return super().tao_o_nhap(parent, truong, gia_tri)

        toa_nha = self.app.dieu_phoi.lay_tat_ca(ToaNha)
        lua_chon = {
            f'{toa.ten} ({ma})': str(ma)
            for ma, toa in sorted(toa_nha.items(),
                                  key=lambda item: str(item[1].ten).casefold())
        }
        o = ttk.Combobox(parent, state='normal', width=40)
        gan_goi_y_combobox(o, lua_chon)
        self._ma_theo_nhan_toa = lua_chon
        if gia_tri:
            o.set(next((nhan for nhan, ma in lua_chon.items()
                        if ma == str(gia_tri)), ''))
        return o

    def chuan_hoa_du_lieu_form(self, data, o_nhap):
        data = super().chuan_hoa_du_lieu_form(data, o_nhap)
        if 'toa_nha' in data:
            ma = self._ma_theo_nhan_toa.get(data['toa_nha'])
            if ma is None:
                raise ValueError('Hãy chọn Tòa nhà từ danh sách gợi ý theo tên.')
            data['toa_nha'] = ma
        return data

    def cap_nhat_mau(self):
        # Dùng bảng của lớp cha; chỉ bổ sung màu cho tình trạng phòng.
        super().cap_nhat_mau()
        if not hasattr(self, 'bang'):
            return
        toi = getattr(self.winfo_toplevel(), 'chu_de_hien_tai', 'LIGHT') == 'DARK'
        mau = {
            'phong_trong': ('#393D43', '#E0E3E8') if toi else ('#E7E7E7', '#555B65'),
            'phong_co_nguoi': ('#303F52', '#F3F7FF') if toi else ('#EAF4FF', '#23354C'),
            'phong_day': ('#66343D', '#FFF0F1') if toi else ('#FBE2E2', '#962626'),
            'phong_luu_tru': ('#49365F', '#F4E9FF') if toi else ('#EEE5FF', '#60358F'),
        }
        for tag, (nen, chu) in mau.items():
            self.bang.tag_configure(tag, background=nen, foreground=chu)

    def hien_thi_danh_sach(self, data):
        # Giữ nguyên giao diện bảng và các thao tác CRUD của lớp cha.
        ds = list(data.values()) if isinstance(data, dict) else list(data)
        super().hien_thi_danh_sach(ds)

        # Xác định số người đang ở từ hợp đồng còn hiệu lực.
        nguoi_theo_phong = self._sinh_vien_dang_o_theo_phong()
        ma_hoat_dong = None
        if self.doc_luu_tru():
            ma_hoat_dong = {
                str(ma) for ma in self.app.dieu_phoi.lay_tat_ca(Phong)
            }

        for phong in ds:
            ma = str(phong.ma)
            so_nguoi = len(nguoi_theo_phong.get(ma, []))
            if ma_hoat_dong is not None and ma not in ma_hoat_dong:
                tag = 'phong_luu_tru'
            elif phong.suc_chua > 0 and so_nguoi >= phong.suc_chua:
                tag = 'phong_day'
            elif so_nguoi == 0:
                tag = 'phong_trong'
            else:
                tag = 'phong_co_nguoi'
            self.bang.item(ma, tags=(tag,))
