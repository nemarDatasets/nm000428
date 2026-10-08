excitatory_z=[];
inhibitory_z=[];

load('TJ049sz1_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('TJ049sz2_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('TJU_41sz2_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('428_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('439_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('461_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('462ex_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('462sz11_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('487_038_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('487_044_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('488_010_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;
load('489_000_PA(20-30).mat')
for i=1:numel(spikephase(1,:))
    if isequal(spikephase{2,i},'ISOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'ESOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      inhibitory_z=[inhibitory_z z];
    end;
    if isequal(spikephase{2,i},'INOZ')
      [pval z] = circ_rtest(spikephase{1,i})
      excitatory_z=[excitatory_z z];
    end;
end;