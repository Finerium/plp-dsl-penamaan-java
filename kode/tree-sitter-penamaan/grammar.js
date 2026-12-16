// Grammar Tree-sitter DSL penamaan Java.
// Bedanya dengan grammar.lark: gaya penamaan langsung dipasang di posisi nama,
// jadi nama yang tidak sesuai gaya membuat derivasi gagal (muncul node ERROR).
module.exports = grammar({
  name: 'penamaan_java',

  rules: {
    // 1. struktur deklarasi
    program: $ => repeat1($.kelas),
    kelas: $ => seq('class', $.nama_kelas,
                    '{', repeat(choice($.atribut, $.method)), '}'),
    atribut: $ => seq($.tipe, $.nama_atribut, ';'),
    method: $ => seq($.tipe, $.nama_method, '(', ')', '{', '}'),

    // 2. posisi nama
    nama_kelas: $ => $.pascal_case,
    nama_atribut: $ => $.camel_case,
    nama_method: $ => $.camel_case,

    // 3. gaya penamaan
    pascal_case: $ => /[A-Z][A-Za-z0-9]*/,
    camel_case: $ => /[a-z][A-Za-z0-9]*/,

    // 4. token
    tipe: $ => /[A-Za-z][A-Za-z0-9]*/,
  },
});
