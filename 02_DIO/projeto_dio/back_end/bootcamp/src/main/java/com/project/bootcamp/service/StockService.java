package com.project.bootcamp.service;


import com.project.bootcamp.exceptions.BusinessException;
import com.project.bootcamp.exceptions.NotFoundException;
import com.project.bootcamp.mapper.StockMapper;
import com.project.bootcamp.model.Stock;
import com.project.bootcamp.model.dto.StockDTO;
import com.project.bootcamp.repository.StockRepository;
import com.project.bootcamp.util.MessageUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

@Service
public class StockService {

    @Autowired
    private StockRepository repository;

    @Autowired
    private StockMapper mapper;


    @Transactional
    public StockDTO save(StockDTO dto) {
        validateUnique(repository.findByNameAndDate(dto.getName(), dto.getDate()));
        return persist(dto);
    }

    @Transactional
    public StockDTO update(StockDTO dto) {
        validateUnique(repository.findByStockUpdate(dto.getName(), dto.getDate(), dto.getId()));
        return persist(dto);
    }

    @Transactional(readOnly = true)
    public List<StockDTO> findAll() {
        return mapper.toDto(repository.findAll());
    }

    @Transactional(readOnly = true)
    public StockDTO findById(Long id) {

    return repository.findById(id).map(mapper::toDto).orElseThrow(NotFoundException::new);

    }

    public StockDTO delete(Long id) {
        StockDTO dto = this.findById(id);
        repository.deleteById(dto.getId());
        return dto;

    }

    @Transactional(readOnly = true)
    public List<StockDTO> findByToday() {
    return repository.findByToday(LocalDate.now()).map(mapper::toDto).orElseThrow(NotFoundException::new);

    }

    private void validateUnique(Optional<Stock> optionalStock) {
        if (optionalStock.isPresent()) {
            throw new BusinessException(MessageUtils.STOCK_ALREADY_EXISTS);
        }
    }

    private StockDTO persist(StockDTO dto) {
        Stock stock = mapper.toEntity(dto);
        repository.save(stock);
        return mapper.toDto(stock);
    }
}
