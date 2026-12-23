\\ Direct trace-lattice search for the small examples in compare_pari.py.
\\ Input: D squarefree, c a vector of coefficient pairs, a a positive target.
\\ Output: [success, number of stored columns, one vector of coordinates].
\\ On this bounded corpus flag 0 is fast. Flag 2 checks the enumeration again.
trace_search(D, c, a, flag = 0) = {
  my(t = (D % 4 == 1), u = if(t, (D-1)/4, D), T = 2*a[1]+t*a[2]);
  my(r = #c, H = matrix(2*r, 2*r), J = matrix(2*r, 2*r));
  \\ omega^2 = u + t*omega. Store trace and omega coordinate separately.
  for(i = 1, r,
    my(x = c[i][1], y = c[i][2], j = 2*i-1);
    my(b = x + t*y, h = 2*x + t*y, k = 2*u*y + t*b);
    H[j,j] = h; H[j+1,j] = H[j,j+1] = k; H[j+1,j+1] = u*h+t*k;
    J[j,j] = y; J[j+1,j] = J[j,j+1] = b; J[j+1,j+1] = u*y+t*b;
  );
  my(E = qfminim(H, T, , flag), V = E[3], n = matsize(V)[2]);
  if(2*n != E[1], error("Incomplete vector list"));
  for(i = 1, n,
    my(v = V[,i]);
    if(v~ * H * v == T && v~ * J * v == a[2], return([1, n, Vec(v)]))
  );
  [0, n, []]
}
