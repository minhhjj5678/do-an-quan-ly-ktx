"""Danh mục vi phạm: mã tự sinh, chọn Sinh viên bằng danh sách gợi ý."""
from tkinter import ttk

from thuc_the.ky_tuc_xa import SinhVien
from thuc_the.vi_pham import ViPham
from ..dung_chung.ho_tro import gan_goi_y_combobox
from .danh_muc_co_so import ManHinhDanhMucCoSo


class ManHinhViPham(ManHinhDanhMucCoSo):
    NGHIEP_VU_CHI_TIET = (('Xử lý vi phạm', 'xu_ly_vi_pham'),)
    LOAI = ViPham
    TIEU_DE = 'Quản lý vi phạm'
    MO_TA = 'Ghi nhận vi phạm; mở Chi tiết để xử lý vi phạm.'
    TRUONG = ['ma', 'sinh_vien', 'ngay_vi_pham', 'mo_ta', 'hinh_thuc_ky_luat', 'trang_thai']
    BAT_BUOC = ['sinh_vien', 'ngay_vi_pham', 'mo_ta', 'hinh_thuc_ky_luat']
    TRUONG_CHI_DOC_KHI_TAO = {'trang_thai'}
    CHO_PHEP_SUA = False  # Thực thể ViPham không hỗ trợ cập nhật sau khi tạo.

    @staticmethod
    def ten_truong(truong):
        if truong == 'sinh_vien':
            return 'Sinh viên (họ tên - MSSV)'
        return ManHinhDanhMucCoSo.ten_truong(truong)

    def tao_o_nhap(self, parent, truong, gia_tri):
        if truong != 'sinh_vien':
            return super().tao_o_nhap(parent, truong, gia_tri)

        ds_sv = self.app.dieu_phoi.lay_tat_ca(SinhVien)
        self._nhan_sinh_vien = {
            f'{sv.ten} ({ma})': str(ma)
            for ma, sv in sorted(ds_sv.items(), key=lambda item: str(item[1].ten).casefold())
        }
        o = ttk.Combobox(parent, state='normal', width=40)
        gan_goi_y_combobox(o, self._nhan_sinh_vien)
        if gia_tri:
            o.set(next((nhan for nhan, ma in self._nhan_sinh_vien.items()
                        if ma == str(gia_tri)), ''))
        return o

    def chuan_hoa_du_lieu_form(self, data, o_nhap):
        data = super().chuan_hoa_du_lieu_form(data, o_nhap)
        ma = self._nhan_sinh_vien.get(data.get('sinh_vien', '').strip())
        if ma is None:
            raise ValueError('Hãy chọn Sinh viên từ danh sách gợi ý theo họ tên hoặc MSSV.')
        data['sinh_vien'] = ma
        return data
