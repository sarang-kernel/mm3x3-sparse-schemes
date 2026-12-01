"""
We remark for the reader, that Heule et. al. use a transposed version of the matrices
for their dataset, so even though my SLP algorithms represent elements in column major
format, parts of this algorithm is in row-major format.
"""

import sympy as sp

BU = sp.Matrix(
    [
        [0, -1, 0, 0, -1, 0, 0, 0, 0],
        [0,  1, 0, 0,  0, 0, 1, 0, 0],
        [0,  0, 0, 0,  1, 0, 0, 0, 0],
        [0,  0, 0, 0,  0, 0, 0, 0, -1],
        [0,  0, 0, -1, 0, 0, 0, 0, 0],
        [0,  0, 0, 1,  0, 0, 0, 1, 1],
        [1,  0, 0, 0,  0, -1, 0, 0, 0],
        [0,  0, 1, 0,  0, 0, 0, 0, 0],
        [0,  0, 0, 0,  0, 1, 0, 0, 0],
    ]
)

BV = sp.Matrix(
    [
        [0, 0, 0, 0, 0, 1, 0, 0, 0],
        [0, 0, 1, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, 0, 0, 1, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 1, 0, 0, 0, 1],
        [0, 0, 0, 1, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 1, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 1],
        [0, 0, 0, 1, 0, 0, 0, 1, 0],
    ]
)

BW = sp.Matrix(
    [
        [0, 0,  0, 0,  0,  0,  0, 1, 0],
        [0, 0, -1, 0,  0,  0,  0, 0, 1],
        [0, 1,  0, 0,  0,  0,  0, 0, 0],
        [0, 0, -1, 0,  0,  0,  0, 0, 0],
        [0, 0,  0, 1,  0,  0,  0, 0, 0],
        [0, 1,  0, 0,  1, -1,  0, 0, 0],
        [0, 0,  0, 0, -1,  0,  0, 0, 0],
        [1, 0,  0, 0,  0,  0, -1, 0, 0],
        [0, 0,  0, 0,  0,  0, -1, 0, 0],
    ]
)

A_vec = sp.Matrix([sp.Symbol(f"A_{i, j}", commutative=False) for i in range(3) for j in range(3)])
B_vec = sp.Matrix([sp.Symbol(f"B_{i, j}", commutative=False) for i in range(3) for j in range(3)])

A_vec_prime = BU.inv() @ A_vec
B_vec_prime = BV.inv() @ B_vec


def compute_U_prime(A_vec):
    A11, A12, A13, A21, A22, A23, A31, A32, A33 = list(A_vec)

    u1 = A13 + A31
    u2 = A23 - A33
    u3 = A11 - u2
    u4 = A12 + A22
    u9 = A11 + u1
    u10 = A12 + u1
    u11 = A32 - u2
    u17 = A21 - A12
    u13 = A31 - u17
    u15 = u11 - A13
    u19 = A21 + u11
    u23 = A32 + u17

    return {
        1: u1, 2: u2, 3: u3, 4: u4, 5: A33, 6: u3, 7: u4, 8: A33, 9: u9, 10: u10, 11: u11, 12: A13, 13: u13, 
        14: A21, 15: u15, 16: A31, 17: u17, 18: A22, 19: u19, 20: A23, 21: A32, 22: A12, 23: u23
    }


def compute_V_prime(B_vec):
    B11, B12, B13, B21, B22, B23, B31, B32, B33 = list(B_vec)

    v1 = B21 - B12
    v2 = B32 + v1
    v4 = B33 - B13
    v7 = B23 - v2
    v10 = B11 - v1
    v11 = B11 + B22
    v17 = B33 - B21
    v13 = B22 + v17
    v15 = B33 + v11
    v18 = B31 - v2
    v19 = B31 - v11
    v23 = B32 - v17

    return { 
        1: v1, 2: v2, 3: B23, 4: v4, 5: v4, 6: B13, 7: v7, 8: v7, 9: B12, 10: v10, 11: v11, 12: B11,
        13: v13, 14: B22, 15: v15, 16: B21, 17: v17, 18: v18, 19: v19, 20: v18, 21: B33, 22: B32, 23: v23
    }

def compute_W_prime(M):
    s1 = M[7] - M[16]
    s2 = M[1] - M[12]
    s3 = M[14] - M[5]
    s4 = M[8] - M[2]
    s5 = M[17] - M[8]
    s6 = M[13] + M[4]
    s7 = M[22] + s1
    s8 = M[16] - s2
    s9 = s3 - M[21]
    s10 = s4 - M[20]
    s11 = M[21] + s5
    s12 = M[14] + s6
    s13 = M[10] - s8
    s14 = M[9] - s8
    s15 = s10 - M[11]
    s16 = s10 - M[12]
    s17 = M[22] + s11
    s18 = M[16] + s12
    s19 = M[18] + s13
    s20 = s14 - M[20]
    s21 = M[14] - s15
    s22 = s16 - M[3]
    s23 = M[6] + s16
    s24 = M[23] + s17
    s25 = M[17] + s18
    s26 = M[19] + s21
    s27 = s23 - M[15]
    s28 = M[19] - s27

    return {1: s24, 2: s20, 3: s26, 4: s22, 5: s25, 6: s28, 7: s9, 8: s19, 9: s7}


u = compute_U_prime(A_vec_prime)
v = compute_V_prime(B_vec_prime)

M = {i: u[i] * v[i] for i in range(1, 24)}

w_prime = compute_W_prime(M)
w_prime_vec = sp.Matrix([w_prime[i] for i in range(1, 10)])
C_vec_col_major = BW.inv() @ w_prime_vec

C = sp.expand(
    sp.Matrix(
        3,
        3,
        lambda i, j: C_vec_col_major[3 * j + i],
    )
)

print(C)

# easier to verify this way
A = sp.Matrix([[sp.Symbol(f"A_{i, j}", commutative=False) for j in range(3)] for i in range(3)])
B = sp.Matrix([[sp.Symbol(f"B_{i, j}", commutative=False) for j in range(3)] for i in range(3)])
diff = sp.simplify(sp.expand(C - A @ B))
print("-" * 32)
print(diff)
